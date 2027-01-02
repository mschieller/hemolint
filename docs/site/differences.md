---
title: Differences from hadolint
description: Where Pagurus does something else than hadolint 2.17.0 on purpose.
---

The output, the files and the exit status are the same, byte for byte. Error messages on standard error may have
other words, but they mean the same.

Before each release, a comparison covers 1,351 Dockerfiles from public repositories, 1,156 from hadolint's own
tests, thousands of random changes of those, and more than 1,500 command lines, config files and environments. It only
allows these differences:

- `--help`, `--version` and the scripts for completion name Pagurus, which has a version number of its own. The
  reports still name hadolint, because other programs read that.
- `pagurus update` [gets the newest version](install.mdx#update-it), unless there's a file called `update`.
- hadolint crashes on a few Dockerfiles, such as one with `WORKDIR a`, and on config files that aren't UTF-8.
  Pagurus goes on.
- The output is UTF-8 in every locale. hadolint stops at a character that the locale doesn't have, and in a message
  about syntax also at a file name that isn't UTF-8.
- The rules about commands skip a script that's nested very deeply, about 250 command substitutions inside each
  other, and Pagurus says so. From about 310 there are no `SC` findings either, only an SC1072 that says why.
- A script whose functions call each other 700 levels deep, or in very many ways, such as 10 functions that each
  call all the others, also gets that SC1072 instead of the other `SC` findings. So does one with very much to
  compare, such as thousands of variables with similar names. The `DL` rules still check both.
- When the scripts of one Dockerfile take too long together, each script after that gets an SC1072 that says so,
  instead of its other `SC` findings. The Dockerfile that needs the most, out of those in the comparison, uses 3% of
  the limit.
- hadolint is a Haskell program and takes options such as `+RTS -s -RTS` for its runtime. Pagurus doesn't.
- Without the variable `HOME`, Pagurus doesn't look for a config file in the home directory.
- It refuses a config file with half of a surrogate pair, such as `"\ud83d"`, and goes on without it.

[known-differences.toml](https://github.com/hemocyte/pagurus/blob/main/docs/known-differences.toml) has the
cause and evidence for each. If you find another one, please
[report it](https://github.com/hemocyte/pagurus/issues/new?template=differs.yml).
