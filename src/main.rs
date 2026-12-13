use anyhow::{bail, ensure, Context, Result};
use std::{env, fs, process::Command};

fn main() {
    if let Err(err) = run_submission() {
        eprintln!("{err:#}");
        std::process::exit(125);
    }
}

fn run_submission() -> Result<()> {
    let args: Vec<_> = env::args().collect();
    ensure!(
        args.len() == 3,
        "usage: recoverybench LANGUAGE SOURCE < traces"
    );
    let (repo, ext, run) = match args[1].as_str() {
        "python" => ("python", "py", "python -I /input/main.py"),
        "typescript" => (
            "node",
            "ts",
            "node --experimental-strip-types /input/main.ts",
        ),
        "cpp" => (
            "gcc",
            "cpp",
            "g++ -std=c++20 /input/main.cpp -o app && ./app",
        ),
        "rust" => (
            "rust",
            "rs",
            "rustc --edition 2021 /input/main.rs -o app && ./app",
        ),
        "go" => ("golang", "go", "go build -o app /input/main.go && ./app"),
        _ => bail!("unsupported language"),
    };
    let image = include_str!("../images.lock")
        .lines()
        .find(|s| s.contains(&format!("/{repo}@")))
        .context("missing image")?;
    let dir = tempfile::tempdir()?;
    let code = fs::read(&args[2])?;
    ensure!(code.len() <= 65536, "source too large");
    fs::write(dir.path().join(format!("main.{ext}")), code)?;
    // Reserve exit 125 for infrastructure failures, even if the submission
    // deliberately exits with a Podman-reserved code.
    let script = format!(
        "ulimit -f 65536; ( {run} ) >out 2>err; rc=$?; \
         head -c 4096 err >&2; head -c 262144 out; test $rc -eq 0"
    );
    let mount = format!("{}:/input:ro,Z", dir.path().display());
    let status = Command::new("podman")
        .args([
            "run",
            "--rm",
            "-i",
            "--network=none",
            "--read-only",
            "--cap-drop=all",
            "--security-opt=no-new-privileges",
            "--memory=1g",
            "--cpus=2",
            "--pids-limit=128",
            "--timeout=60",
            "--log-driver=none",
            "--tmpfs=/work:exec,size=512m",
            "-w",
            "/work",
            "-e",
            "HOME=/work",
            "-e",
            "GOCACHE=/work/cache",
            "-e",
            "GOMAXPROCS=2",
            "-v",
            &mount,
            image,
            "sh",
            "-c",
            &script,
        ])
        .status()?;
    if !status.success() {
        std::process::exit(status.code().unwrap_or(1));
    }
    Ok(())
}
