---
title: Use
description: How to check Dockerfiles, turn findings off or change their level, write reports, and run Pagurus in CI.
---

Give Pagurus one Dockerfile, or several:

```sh
pagurus Dockerfile
pagurus Dockerfile services/*/Dockerfile
```

With `-` it reads standard input:

```sh
pagurus - < Dockerfile
```

## Read a finding

```text
Dockerfile:4 SC2086 info: Double quote to prevent globbing and word splitting.
```

A finding has the file and line, the code of the rule, the level and what's wrong. The levels are `error`,
`warning`, `info` and `style`.

hadolint's documentation explains [the `DL` rules](https://github.com/hadolint/hadolint/wiki), and
ShellCheck's [the `SC` ones](https://www.shellcheck.net/wiki/). The `SC` rules are about the shell scripts in
`RUN` instructions. Like hadolint, Pagurus shows one `SC` finding for each `RUN`, the last one. So after you fix
that, another one may turn up.

## Choose what counts

Turn a rule off, or give it another level:

```sh
pagurus --ignore DL3008 --error DL3006 Dockerfile
```

By default any finding of the level `info` or higher makes Pagurus fail. With a threshold, only errors do:

```sh
pagurus --failure-threshold error Dockerfile
```

A [config file](config-file.md) keeps such choices for a whole project, and
[comments in a Dockerfile](in-a-dockerfile.md) for one file or instruction. [Exit status](exit-status.md) has the
details for scripts and CI.

## Write a report

`--format` picks another [format](formats.md), for other programs to read. Give `-f` and `-o` more than once to
write several reports in one go. This writes SARIF to a file, and text to the terminal:

```sh
pagurus -f sarif -o out.sarif -f tty -o - Dockerfile
```

## In CI

Pagurus fails when it finds something, so a job only has to install and run it. This is a workflow for GitHub
Actions:

```yaml title=".github/workflows/dockerfile.yml"
name: Dockerfile
on: [push, pull_request]
permissions:
  contents: read
jobs:
  pagurus:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v7
      - name: Install Pagurus
        run: |
          curl -fsSL https://hemocyte.github.io/pagurus/install.sh | sh -s -- --version 0.2.2
          echo "$HOME/.local/bin" >> "$GITHUB_PATH"
      - run: pagurus Dockerfile
```

Other systems need the same first command, and `~/.local/bin` in the `PATH`. Without `--version`, a job gets
the newest version, which can have new findings. For GitLab, `--format gitlab_codeclimate` writes a report that
merge requests can show.
