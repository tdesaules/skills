package main

import (
	"fmt"
	"os"
	"syscall"
)

func main() {
	args := []string{"actionlint", "-shellcheck=", "-pyflakes=", "-config-file", ".github/actionlint.yaml",
		".github/workflows/development.yaml", ".github/workflows/release.yaml", ".github/workflows/maintenance.yaml"}
	if err := syscall.Exec("/actionlint", args, os.Environ()); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
