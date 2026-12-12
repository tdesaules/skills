package main

import (
	"fmt"
	"os"
	"syscall"
)

func main() {
	args := []string{"actionlint", "-shellcheck=", "-pyflakes=", "-config-file", ".github/actionlint.yaml",
		".github/workflows/main.yml", ".github/workflows/release.yml", ".github/workflows/maintenance.yml"}
	if err := syscall.Exec("/actionlint", args, os.Environ()); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
