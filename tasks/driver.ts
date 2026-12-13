import { readFileSync } from "node:fs";

for (const line of readFileSync(0, "utf8").trim().split("\n")) {
    const numbers = line.split(" ").map(Number);
    const state = new Map<number, number>();
    let balance = 10;
    const output: number[] = [];
    for (let i = 0; i < numbers.length; i += 3) {
        const [op, key, arg] = numbers.slice(i, i + 3);
        let value: number;
BODY
        output.push(value);
    }
    console.log(output.join(" "));
}
