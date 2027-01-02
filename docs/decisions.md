# Decisions

Choices made while porting, with the reason for each. Where Pagurus does something else than
hadolint, [known-differences.toml](known-differences.toml) has the details.

## What it's compared with

- **ShellCheck 0.12.0.** hadolint's `ThirdPartyNotices.txt` says 0.11.0, but the strings in the
  release binary say `ShellCheck-0.12.0`, and the binary wins. Limulus follows the same version.
- **Versions of the libraries.** The release binary also names the Haskell libraries in it, for
  example `megaparsec-9.7.1` and `HsYAML-0.2.1.6`. Those versions are what the port follows.
  `scripts/setup --library` fetches their sources.
- **Standard output, files and exit codes have to be the same byte for byte.** Standard error
  only has to mean the same.

## Behaviour

- **Order of findings.** hadolint sorts findings by line with `unstableSort` from `containers`,
  so the order within a line depends on the shape of a finger tree. Pagurus follows that
  algorithm instead of using a stable sort, because the order is part of every report.
- **One `SC` finding for each `RUN`.** hadolint collects ShellCheck's findings in a way that
  keeps only the last for each instruction. Pagurus does the same.
- **Error messages from the parser** are megaparsec's, with its lists of what it expected. The
  Dockerfile parser is written as the same grammar, so that the messages come out the same.
- **Reports name hadolint.** Formats such as SARIF and Checkstyle have the name and version of the
  tool in them. Other programs read those, so Pagurus writes hadolint's.
- **`--version` and `--help` name Pagurus.** `--version` prints only its own version, because a program that
  prints three of them leaves the reader to guess which one is meant.
- **`--help` says that `--ignore` replaces the list in the config file**, because hadolint's does. Both
  add to it.
- **Output files are written in place**, as hadolint does. A link stays a link, a file that can't be
  written gives an error, and `/dev/stdout` works. Blood's `Fs.write` would make a new file and rename it.
- **Scripts beyond the limits of the shell parser** are reported on standard error, with the line. The limits are
  on nesting and on the number of steps, and exist so that no script can crash the parser or keep it busy.
  Rules about commands skip such a script. Limulus has a limit too, which is a bit higher.
- **Scripts beyond the limits of Limulus** get one finding, SC1072, that says why. Limulus also stops at functions
  that call each other too deeply or in too many ways, and when its checks have too much to compare. The shell
  parser reads those scripts without a problem, so the rules about commands still check them, and nothing is on
  standard error.
- **The scripts of a Dockerfile have one limit together**, 3 million steps, as many as Limulus allows for checking
  one. So the work doesn't grow with the number of long scripts. Each script after that gets an SC1072 that says
  why. Those of `ONBUILD` come after the others. The limit counts for each file by itself, and what's reported
  doesn't depend on the number of threads. A script that reaches the limit of Limulus on steps leaves none for those
  after it. No real Dockerfile we have needs more than 3% of the steps.
- **Output is always UTF-8.** hadolint follows the locale and fails on characters that it
  can't write.
- **Names of files that aren't UTF-8** are opened with the bytes they have. Reports show a `�` for each byte that
  isn't UTF-8, like hadolint's, so two files can look the same there.
- **Without `HOME`**, Pagurus doesn't look for a config file in the home directory. hadolint
  looks up the user in the system's database first.
- **Options of the Haskell runtime**, `+RTS .. -RTS`, are arguments like any other.

## Code

- **One program.** Pagurus once started the program `shellcheck` for every script. Checking them in the same
  process takes a fraction of the time, and there's nothing else to install and no version to get wrong.
  Only `pagurus` has the capability `.Process`, for `pagurus update`. Blood refuses code in the other packages
  that would start a program.
- **`pagurus update` is a command only without a file called `update`.** So a command line that works with
  hadolint still does the same. The command is in the package `update` of
  [plasma](https://github.com/hemocyte/plasma), which our other programs share. It starts `curl` for the
  downloads, so Pagurus has no TLS of its own. The names of the archives in a release can't change, because the
  programs that people have look for them.
- **The shell checks come from Limulus**, as a dependency at a tag and not as a copy. Fixes to a check then belong
  in one place. `rules` calls it directly, without a service between them, because there's no second way to
  check a script.
- **Pagurus uses Limulus's shell parser too**, for the rules about commands. A script that ShellCheck refuses
  has no commands for the rules either, so both have to accept the same scripts. `scripts/compare-shell` checks
  that for the way in which `rules` uses the parser.
- **Packages.** `dockerfile`, `rules`, `report`, `config` and `pagurus`, plus `probe`, a development tool.
  Formats, config and the command line are apart, because a formatter doesn't need to know about config
  files.
- **Speed.** What helped most, for changes that have to keep it:
  - The Dockerfile parser collects what it needs for messages only in a second parse, after a
    failure. In the first one its combinators look at the position and the result, and nothing else.
  - In a Dockerfile with many scripts, all processors read those too. That took 12% off the time for the
    one with the most scripts.
  - The first character of an instruction, word or command decides which alternatives are worth trying.
  - Each Dockerfile has a mark for the commands in it, so rules about `yum` don't look at files without it.
  - The variables that a script can count on are set by one `export` in front of it, and not by one for each
    as in hadolint. Every Dockerfile has at least eight such variables, so this took 23% off the time for
    1048 files. Empty lines keep the line numbers that some messages have.
  - Lists of names in the rules are constants, and passing them on doesn't allocate.
  - Files are read and parsed on all processors, then the scripts of all files are checked one by one, and
    then the rules run. A single Dockerfile with many scripts gains from that as well as many files. 1048 files
    take 141 ms with six threads instead of 660 ms with one. Below about 16 kB of Dockerfiles or 4 kB of
    scripts, starting threads takes longer than it saves, so then there's one.
  - The program is static, which saves about a fifth of a millisecond at each start.
- **The program for Linux on x86-64 runs on any such processor.** A build for processors with AVX2 took 195 ms for
  those files when the released one took 193 ms.
- **No profile-guided build.** It made an earlier version 9% faster, but it needs a profile that has to be
  made again after changes.
- **`musl` isn't used for the static program**, because its memory functions took almost twice as long
  for many files.
- **SPDX identifiers** are a list of the 666 in `Cabal-syntax`, which hadolint uses, and not the
  current SPDX list.

## Tests

- **Ported tests are generated.** `scripts/port-tests` evaluates the Haskell specs with a small
  interpreter and writes Blood tests, which are in the repository. `--check` fails when they're out
  of date. [upstream-tests.md](upstream-tests.md) lists every spec.
- **The corpus is a list of commits and SHA-256 sums**, not the files, which have many licenses.
- **Held-out files.** `scripts/compare` leaves them out unless told, and then says only how many
  differ. The first set was 210 of 1048 real files, chosen at random. The present one was added after
  that: 270 files chosen at random, and 33 for having CRLF or `ONBUILD`, which were rare. Files from
  upstream tests were never held out, because those tests were ported.
