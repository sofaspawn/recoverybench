package main

import (
    "bufio"
    "fmt"
    "os"
    "strconv"
    "strings"
)

func main() {
    input := bufio.NewScanner(os.Stdin)
    for input.Scan() {
        fields := strings.Fields(input.Text())
        state := make(map[int]int)
        balance := 10
        var output []string
        for i := 0; i < len(fields); i += 3 {
            op, _ := strconv.Atoi(fields[i])
            key, _ := strconv.Atoi(fields[i+1])
            arg, _ := strconv.Atoi(fields[i+2])
            var value int
BODY
            output = append(output, strconv.Itoa(value))
        }
        fmt.Println(strings.Join(output, " "))
    }
}
