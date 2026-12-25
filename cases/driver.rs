MODULE
fn main() {
    use std::io::{self, BufRead};
    for line in io::stdin().lock().lines() {
        println!("{}", solve(&line.unwrap()));
    }
}
