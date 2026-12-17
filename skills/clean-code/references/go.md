# Go
Verify versions with `fresh-docs`.

## Tooling
- `gofmt` / `goimports`; `golangci-lint` with `govet`, `staticcheck`, `errcheck`, `gocyclo` (≤ 10), `revive`, `gosec`.
- `go test -race ./...` for anything concurrent.

## Idioms
- Return errors, wrap with context (`fmt.Errorf("load user %d: %w", id, err)`); check every error.
- Accept interfaces, return structs; define interfaces where they're consumed, small (1–3 methods).
- Pass `context.Context` as the first parameter for anything that does I/O; respect cancellation.
- No package-level mutable state; constructor functions (`NewX`) for dependencies.
- Table-driven tests.
