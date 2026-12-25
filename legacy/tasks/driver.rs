use std::collections::HashMap;
use std::io::{self, BufRead};

fn main() {
    for line in io::stdin().lock().lines() {
        let numbers: Vec<i32> = line.unwrap().split_whitespace()
            .map(|s| s.parse().unwrap()).collect();
        let mut state = HashMap::<i32, i32>::new();
        let mut balance = 10;
        let mut output = Vec::new();
        for triple in numbers.chunks_exact(3) {
            let (op, key, arg) = (triple[0], triple[1], triple[2]);
            let value: i32;
BODY
            output.push(value.to_string());
        }
        println!("{}", output.join(" "));
    }
}
