"""Command lines, config files and environments for scripts/compare --cases."""
import re
import sys

SAMPLE = b"""FROM debian
LABEL a=b version=1 mail=x@y.z
RUN cd /tmp && apt-get install -y foo
RUN echo $FOO | cat
MAINTAINER me
CMD ls
"""
GOOD = b"FROM debian:12\nUSER 1000:1000\n"
BROKEN = b"FROM debian\nRUNN x\n"
FILES = {"Dockerfile": SAMPLE, "good": GOOD, "broken": BROKEN, "-dash": GOOD, "with space": GOOD, "dir/Dockerfile": SAMPLE,
         "empty": b"", "update": SAMPLE}

COMMAND_LINES = """

--
-
- -
Dockerfile
good
broken
good broken Dockerfile
Dockerfile Dockerfile
update
update --check
update -f json
good update
empty
dir
nonexist
good nonexist
Dockerfile --no-shellcheck
Dockerfile --no-fail
broken --no-fail
Dockerfile --no-color
Dockerfile --no-color=x
Dockerfile --no-col
Dockerfile --no-fail --no-fail
Dockerfile -V
Dockerfile -V -V
Dockerfile -Vv
-vV
-v -v
-V good
--verbose -v
--unknown
-x
-xV Dockerfile
-f
--format
-f json Dockerfile
-fjson Dockerfile
-f=json Dockerfile
--format=json Dockerfile
--format= Dockerfile
-f JSON Dockerfile
-f bad Dockerfile
-f json -f json Dockerfile
-f json -f tty Dockerfile
-f gnu good Dockerfile broken
-f tty good Dockerfile broken
-f json good Dockerfile broken
-f checkstyle good Dockerfile broken
-f codeclimate good Dockerfile broken
-f gitlab_codeclimate good Dockerfile broken
-f codacy good Dockerfile broken
-f sonarqube good Dockerfile broken
-f sarif good Dockerfile broken
-f junit good Dockerfile broken
-f junit broken broken
-f sarif broken broken
-f codeclimate broken
-f codacy broken
-f gitlab_codeclimate broken
-f codacy -f json Dockerfile
-f json good
-f codeclimate good
-f codacy good
-f junit good
-f checkstyle good good
-f tty --file-path-in-report a/b Dockerfile broken
-f json --file-path-in-report a/b Dockerfile broken
-f checkstyle --file-path-in-report a/b Dockerfile broken
-f codeclimate --file-path-in-report a/b Dockerfile broken
-f gitlab_codeclimate --file-path-in-report a/b Dockerfile broken
-f gnu --file-path-in-report a/b Dockerfile broken
-f codacy --file-path-in-report a/b Dockerfile broken
-f sonarqube --file-path-in-report a/b Dockerfile broken
-f sarif --file-path-in-report a/b Dockerfile broken
-f junit --file-path-in-report a/b Dockerfile broken
--file-path-in-report a --file-path-in-report b Dockerfile
--file-path-in-report= -f json Dockerfile
-o out Dockerfile
-oout Dockerfile
--output=out Dockerfile
-o out -f json Dockerfile
-o out -o two -f json Dockerfile
-o out -f json -f tty Dockerfile
-o out -o out -f json -f gnu Dockerfile
-o - -o out Dockerfile
-o no/such/dir Dockerfile
-o dir Dockerfile
-o out good
--error DL3006 Dockerfile
--error DL3006,DL3008 Dockerfile
--warning DL4000 --info DL4000 Dockerfile
--error DL4000 --warning DL4000 --info DL4000 --style DL4000 Dockerfile
--info DL4000 --warning DL4000 Dockerfile
--style SC2086 Dockerfile
--ignore SC2086 --ignore DL3008 Dockerfile
--ignore dl3008 Dockerfile
--ignore DL3006 --error DL3006 Dockerfile
--ignore
--ignore --no-fail Dockerfile
--error DL1000 broken
--ignore DL1000 broken
--style DL1000 broken
--trusted-registry docker.io Dockerfile
--trusted-registry x --trusted-registry a --trusted-registry x Dockerfile
--trusted-registry= Dockerfile
--require-label a:text Dockerfile
--require-label a Dockerfile
--require-label a: Dockerfile
--require-label :text Dockerfile
--require-label a:bad Dockerfile
--require-label a:url:text Dockerfile
--require-label a:url --require-label a:text Dockerfile
--require-label a:text --require-label a:url Dockerfile
--require-label mail:email --require-label version:semver --require-label b:text Dockerfile
--strict-labels Dockerfile
--strict-labels --require-label a:text Dockerfile
--disable-ignore-pragma Dockerfile
-t error Dockerfile
-terror Dockerfile
-t warning Dockerfile
-t info Dockerfile
-t style Dockerfile
-t none Dockerfile
-t ignore Dockerfile
-t bad Dockerfile
-t Error Dockerfile
--failure-threshold=error good
-t none broken
-t error -t info Dockerfile
-c conf.yaml Dockerfile
-c nonexist Dockerfile
-c nonexist
-c nonexist -v
-c dir Dockerfile
-c conf.yaml -V Dockerfile
-c conf.yaml -c conf.yaml Dockerfile
-c bad.yaml Dockerfile
-c bad.yaml -V Dockerfile
-c bad.yaml -v
-c conf.yaml --no-fail --error DL3008 --ignore DL3015 -V Dockerfile
-- -dash
-dash
-- --no-fail
-- Dockerfile --no-fail
Dockerfile -- good
--no-fail -- Dockerfile
-h
--help
-h --unknown
--unknown -h
Dockerfile -h
--no-fail -h Dockerfile
-hx
-v
--version
--version Dockerfile
-v -h
--bash-completion-script /x/hadolint
--zsh-completion-script /x/hadolint
--fish-completion-script /x/hadolint
"""

COMPLETIONS = [
    ["hadolint"], ["hadolint", ""], ["hadolint", "-"], ["hadolint", "--"], ["hadolint", "--s"], ["hadolint", "--no"], ["hadolint", "-f"],
    ["hadolint", "-f", ""], ["hadolint", "-f", "c"], ["hadolint", "--format", "j"], ["hadolint", "-t", ""],
    ["hadolint", "--failure-threshold", "i"], ["hadolint", "-f", "json", "--f"], ["hadolint", "--no-fail", "--no"],
    ["hadolint", "D"], ["hadolint", "dir/"], ["hadolint", "zzz"], ["hadolint", "-c", ""], ["hadolint", "--", "-"], ["hadolint", "--bad", ""],
    ["hadolint", "good", "--v"], ["hadolint", "-V", "--v"], ["hadolint", "--error", "", ""], ["hadolint", "--error", "x", "--e"],
    ["hadolint", "-o", ""],
]

CONFIG = b"""ignored:
  - DL3000
  - SC1010
override:
  error:
    - DL3001
  warning: [DL3042, DL4000]
  info:
    - DL3032
  style:
    - DL3015
trustedRegistries:
  - docker.io
  - my-company.com:5000
label-schema:
  author: text
  a: url
  version: semver
strict-labels: true
failure-threshold: warning
"""

# Each of these is a whole config file.
CONFIGS = [
    b"", b"\n", b"# only a comment\n", b"---\n", b"---\n...\n", b"--- {}\n--- {}\n", b"{}", b"[]", b"text", b"null", b"~", b"1", b"---\nno-fail: true\n",
    b"%YAML 1.2\n---\nno-fail: true\n", b"%YAML 1.1\n---\nno-fail: true\n", b"\xef\xbb\xbfno-fail: true\n", b"no-fail: true\r\nignored:\r\n- DL3008\r\n",
    b"no-fail: \xff\n", b"\tno-fail: true\n", b"no-fail:\ttrue\n", b"no-fail:true\n", b"no-fail: true # c\n", b"no-fail: true\n...\n",
    b"no-fail: true\n...\nx\n", b"no-fail: true\n---\n", b"no-fail: true\nno-fail: true\n", b"no-fail: true\n'no-fail': false\n",
    b"unknown: 1\nunknown: 2\n", b"unknown: 1\nno-fail: true\n", b"1: 2\n0x1: 3\n", b"1: 2\n01: 3\n", b"1: 2\n'1': 3\n", b"1.0: 2\n1.00: 3\n", b"1: 2\n1.0: 3\n",
    b"~: 1\nnull: 2\n", b"true: 1\nTrue: 2\n", b"[a]: 1\n[a]: 2\n", b"{a: 1}: 1\n{a: 1}: 2\n", b"? a\n: b\n", b"? no-fail\n: true\n", b"? no-fail\n",
    b"&a no-fail: true\n", b"no-fail: &x true\nno-color: *x\n", b"no-fail: *x\n", b"ignored: &l [DL3008]\noverride: {error: *l}\n",
    b"x: &x {error: [DL3008]}\noverride: *x\n", b"x: &x {error: [DL3008]}\noverride:\n  <<: *x\n", b"&a x: *a\nno-fail: true\n",
    b"!!str no-fail: true\n", b"no-fail: !!bool true\n", b"no-fail: !!str true\n", b"no-fail: !!bool 'true'\n", b"no-fail: !!bool yes\n", b"no-fail: ! true\n",
    b"no-fail: !x true\n", b"no-fail: !<tag:yaml.org,2002:bool> true\n", b"ignored: !!seq [DL3008]\n", b"ignored: !!set [DL3008]\n", b"!!map {no-fail: true}\n",
    b"!x {no-fail: true}\n", b"ignored: [!!str 1]\n", b"ignored: [!!int 1]\n", b"ignored: [!!int a]\n", b"ignored: [!!null '']\n", b"ignored: [!!float 1]\n",
    # A number that doesn't fit in 64 bits is a number too.
    b"ignored: [99999999999999999999]\n", b"ignored: [-0xffffffffffffffffffff]\n", b"label-schema: {0xffffffffffffffffffff: text}\n",
    b"x: !!int 99999999999999999999\nno-fail: true\n", b"x: !!int '-99999999999999999999'\nno-fail: true\n", b"x: !!int 0o7777777777777777777777777\nno-fail: true\n",
    b"x: !!float 99999999999999999999\nno-fail: true\n", b"x: !!float 0xffffffffffffffffffff\nno-fail: true\n",
    b"no-fail: 'true\n", b"no-fail: \"true\\q\"\n", b"ignored: [DL3008\n", b"ignored: [DL3008,]\n", b"ignored: [,DL3008]\n", b"ignored: [DL3008,,DL3015]\n",
    b"ignored: {DL3008}\n", b"ignored:\n- DL3008\n", b"ignored:\n - DL3008\n - DL3015\n", b"ignored:\n - DL3008\n- DL3015\n", b"ignored:\n- DL3008\n - DL3015\n",
    b"ignored:\n- |\n  DL3008\n", b"ignored:\n- |-\n  DL3008\n", b"ignored:\n- >-\n  DL3008\n", b"ignored:\n- \"DL\\x33008\"\n", b"ignored:\n- DL3008 \n",
    b"ignored:\n- DL3008\n  DL3015\n", b"ignored: DL3008\n", b"ignored: DL3008, DL3015\n", b"ignored:\nno-fail: true\n", b"ignored: ~\n", b"ignored: [~]\n",
    b"ignored: [1]\n", b"ignored: ['1']\n", b"ignored: [1.5]\n", b"ignored: [true]\n", b"ignored: ['']\n", b"ignored: [[]]\n", b"ignored: [{}]\n", b"ignored: {}\n", b"ignored: [.inf]\n",
    b"ignored: [.5]\n", b"ignored: [.]\n", b"ignored: [1.]\n", b"ignored: [1e5]\n", b"ignored: [1e]\n", b"ignored: [+1]\n", b"ignored: [-]\n", b"ignored: [- 1]\n", b"ignored: [0x]\n", b"ignored: [0xG]\n",
    b"ignored: [0o8]\n", b"ignored: [-0x1]\n", b"ignored: [.NaN]\n", b"ignored: [.nAn]\n", b"ignored: [yes]\n", b"ignored: [NULL]\n", b"ignored: [nULL]\n", b"ignored: [TRUE]\n", b"ignored: [tRUE]\n",
    b"override: ~\n", b"override: []\n", b"override: x\n", b"override: {}\n", b"override:\n  error: ~\n", b"override:\n  error: DL3008\n", b"override:\n  error: [DL3006]\n  bad: [1]\n",
    b"override:\n  error: [DL3006]\n  error: [DL3008]\n", b"override:\n  error: [1]\n", b"override: {error: [DL3006], warning: [DL3006], info: [DL3006]}\n",
    b"trustedRegistries: docker.io\n", b"trustedRegistries: [docker.io, x, docker.io]\n", b"trustedRegistries: []\n", b"trusted-registries: [docker.io]\n",
    b"label-schema: {a: text}\n", b"label-schema: {a: url, b: email, c: hash, d: semver, e: rfc3339, f: spdx, g: text}\n", b"label-schema: {a: ''}\n", b"label-schema: {a: }\n",
    b"label-schema: {a: ~}\n", b"label-schema: {a: bad}\n", b"label-schema: {a: URL}\n", b"label-schema: {1: url}\n", b"label-schema: {a: 1}\n", b"label-schema: [a]\n", b"label-schema: ~\n", b"label-schema: {}\n",
    b"label-schema: {a: url, a: text}\n", b"strict-labels: true\n", b"strict-labels: 1\n", b"strict-labels: yes\n", b"strict-labels: ~\n", b"disable-ignore-pragma: true\n", b"disable-ignore-pragma: 'true'\n",
    b"failure-threshold: error\n", b"failure-threshold: none\n", b"failure-threshold: ignore\n", b"failure-threshold: bad\n", b"failure-threshold: Error\n", b"failure-threshold: 1\n", b"failure-threshold: ~\n",
    b"format: json\n", b"format: gnu\n", b"format: bad\n", b"format: [json]\n", b"format: ~\n", b"format: 1\n", b"formats: [json]\n", b"formats: [json, gnu]\n", b"formats: json\n", b"formats: ~\n", b"formats: [bad]\n",
    b"formats: [~]\n", b"format: json\nformats: [gnu]\n", b"format: json\nformats: [json]\n", b"output-format: json\n",
    b"no-fail: false\nno-color: true\nverbose: true\n", b"verbose: true\n", b"verbose: 1\n", b"no-color: TRUE\n", b"no-fail: truE\n", b"no-fail: on\n", b"no-fail: 'true'\n", b"no-fail: [true]\n", b"no-fail: bad\nformat: bad\n",
    b"format: bad\nignored: 1\n", b"failure-threshold: bad\nignored: 1\n", b"a: b: c\n", b"a: 'b'c\n", b"a: @b\n", b"a: `b`\n", b"a: %b\n", b"a: b #c\nno-fail: true\n", b"a: b#c\nno-fail: true\n", b"- a\nb: c\n", b"a: b\n- c\n",
    b"a:\n  b: c\n d: e\n", b"a:\n\tb: c\n", b"a: [\n b,\n c ]\nno-fail: true\n", b"a: [\nb ]\nno-fail: true\n", b"a: {\nb: c }\nno-fail: true\n", b"\"no-fail\": true\n", b"no-fail : true\n", b"{no-fail: true}", b"{no-fail: true",
    b"{\"no-fail\":true}", b"{\"no-fail\": true,}", b"{\"ignored\":[\"DL3008\",\"DL3015\"]}", b"{ignored: [DL3008], no-fail}", b"a: |\n  x\n y\nno-fail: true\n", b"a: |2\n   x\nno-fail: true\n", b"a: >\n x\n\n y\nno-fail: true\n",
    b"a: \"x\n  y\"\nno-fail: true\n", b"a: \"\\u00e9\\n\\t\\0\"\nno-fail: true\n", b"a: \"\\ud83d\"\nno-fail: true\n", b"a: ''''\nno-fail: true\n", b"\n\n  no-fail: true\n", b"  no-fail: true\n no-color: true\n", b"no-fail: true\n  \n\t\n",
    b"a: \x01\nno-fail: true\n", b"a: \x7f\nno-fail: true\n", b"a: \xc2\x85\nno-fail: true\n", "a: \u2028\nno-fail: true\n".encode(), "a: é😀\nno-fail: true\n".encode(), "no-fail: true\n".encode("utf-16"), "no-fail: true\n".encode("utf-16-be"),
    # A byte order mark is only allowed at the start of a document and in quotes.
    *(x.replace("^", "\ufeff").encode() for x in ("no-fail: ^true\n", "a: b^\nno-fail: true\n", "a: '^b'\nno-fail: true\n", "a: \"^b\"\nno-fail: true\n",
                                                 "a: |\n  ^b\nno-fail: true\n", "a: &x^ b\nno-fail: true\n", "no-fail: true # ^\n", "# ^\nno-fail: true\n")),
    b"no-fail: true\0\n", b"a: " + b"[" * 8 + b"]" * 8 + b"\nno-fail: true\n", b"a:\n" + b"".join(b" " * i + b"- \n" for i in range(3)), CONFIG,
]

PIECES = [b"  ", b"- ", b": ", b"\n", b"#", b"'", b"\"", b"[", b"]", b"{", b"}", b",", b"&a ", b"*a", b"!", b"!!str ", b"|", b">", b"~", b"true", b"false",
          b"null", b"1", b"0x1", b"1.5", b"---\n", b"...\n", b"%", b"\t", b"\r", b"?", b"-", b" ", b"DL3008", b"error", b"text", b"json", b"<<", b"\\", b"@", b"\xc3\xa9"]

NO, YES = ["0", "n", "no", "false", "", "x"], ["1", "y", "Y", "on", "ON", "true", "True", "yes", "YES"]
ENVIRONMENTS = [{f"HADOLINT_{n}": v} for n in ("NOFAIL", "VERBOSE", "STRICT_LABELS", "DISABLE_IGNORE_PRAGMA") for v in NO + YES] + [
    {"NO_COLOR": ""}, {"NO_COLOR": "0"}, {"HADOLINT_NO_FAIL": "1"},
    *({"HADOLINT_FORMAT": v} for v in ("json", "json,gnu", "bad", "bad,json", "", "json,json", " json", "JSON", "json,")),
    *({f"HADOLINT_OVERRIDE_{level}": v} for level in ("ERROR", "WARNING", "INFO", "STYLE") for v in ("DL3008", "DL3008,DL3015", "", "DL3008, DL3015", "dl3008")),
    *({"HADOLINT_IGNORE": v} for v in ("DL3008", "DL3008,SC2086", "", " DL3008", ",")),
    *({"HADOLINT_TRUSTED_REGISTRIES": v} for v in ("docker.io", "x,a,x", "", ",", "*.io")),
    *({"HADOLINT_REQUIRE_LABELS": v} for v in ("a:text", "a:url,b:email", "a", "a:", "a:bad,c:text", "", ",", "a:url,a:text", "a:text,a:url", ":text", "a:url:x")),
    *({"HADOLINT_FAILURE_THRESHOLD": v} for v in ("error", "warning", "info", "style", "none", "ignore", "bad", "", "ERROR")),
]

LABELS = {
    "email": ["", "a@b", "a@b.c", "a.b@c.d", ".a@b.c", "a.@b.c", "a..b@c.d", "a@b..c", "a@-b.c", "a@b-.c", "a@b_c.d", "\"a b\"@c.d", "\"a\"@c.d", "a b@c.d", "a@[1.2.3.4]", "a@[x]", "a@1.2.3.4", "a+b@c.d", "a@b.c ", " a@b.c",
              "a@b@c.d", "é@b.c", "a@é.c", "A@B.C", "a!#$%&'*+-/=?^_`{|}~@b.c", "(x)a@b.c", "a@b.c(x)", "a@b.1", "@b.c", "a@", "a" * 65 + "@b.c", "a@" + "b" * 64 + ".c", "a,b@c.d", "a:b@c.d", "a@b.c."],
    "url": ["", "http://a", "http://a.b/c?d=e#f", "https://", "http:", "a", "/a/b", "a/b", "a:b", "mailto:a@b.c", "http://a b", "http://a%20b", "http://a%2", "http://[::1]/", "http://[::1", "http://a:80", "http://a:b", "http://a:80a",
            "http://u:p@h/", "ftp://a", "1a://b", "a+b.c-d://e", "http://é", "http://a/é", "http://a/<b>", "http://a/{b}", "http://a/b|c", "http://a/'b'", "http://a/b^c", "//a/b", "http://a/b#c#d", "http://a?b?c", "urn:x:y", "http:///a",
            "http://a_b/", "http://1.2.3.4/", "http://1.2.3.256/", "http://[v1.a]/", "http://a//b", "HTTP://A", "http://a/b[c]", "http://a/?b[c]", "?a", "#a", "http://@a", "http://a@"],
    "hash": ["", "a", "abcdef0", "abcdef", "abcdefg", "ABCDEF0", "0" * 40, "0" * 41, "0" * 64, "0" * 65, "g" * 40, " abcdef0", "sha256:" + "a" * 64, "a" * 39, "a" * 7, "a" * 8, "1234567"],
    "semver": ["", "1", "1.2", "1.2.3", "1.2.3.4", "v1.2.3", "01.2.3", "1.02.3", "1.2.3-a", "1.2.3-a.b", "1.2.3-", "1.2.3+a", "1.2.3+", "1.2.3-a+b", "1.2.3-01", "1.2.3-0a", "1.2.3-a..b", "1.2.3-a_b", " 1.2.3", "1.2.3 ", "1.2.-3",
               "99999999999999999999.0.0", "1.2.3-1.2.3+4.5", "1.2.3--", "1.2.3+a.b-c", "1.2.3+01", "0.0.0", "00.0.0", "1.2.3-é", "1.2.3-a+b+c"],
    "rfc3339": ["", "2020-01-02", "2020-01-02T03:04:05Z", "2020-01-02T03:04:05", "2020-01-02 03:04:05Z", "2020-01-02t03:04:05z", "2020-01-02T03:04:05+01:00", "2020-01-02T03:04:05-01:00", "2020-01-02T03:04:05+0100",
                "2020-01-02T03:04:05+25:00", "2020-01-02T03:04:05+01:60", "2020-01-02T03:04:05.1Z", "2020-01-02T03:04:05.123456789Z", "2020-01-02T03:04:05.1234567890123Z", "2020-01-02T03:04:05.Z", "2020-13-02T03:04:05Z", "2020-02-30T03:04:05Z",
                "2019-02-29T03:04:05Z", "2020-02-29T03:04:05Z", "2020-01-02T24:00:00Z", "2020-01-02T23:59:60Z", "2020-01-02T23:59:61Z", "2020-01-02T23:60:00Z", "0000-01-01T00:00:00Z", "99999-01-01T00:00:00Z", "-2020-01-01T00:00:00Z",
                "2020-1-2T03:04:05Z", "2020-01-02T3:04:05Z", " 2020-01-02T03:04:05Z", "2020-01-02T03:04:05Z ", "2020-01-02T03:04Z", "2020-01-02T03:04:05 Z", "2020-01-02T03:04:05UTC", "2020-01-02T03:04:05-00:00", "2020-01-02T03:04:05,1Z", "2020-01-00T03:04:05Z"],
    "spdx": ["", "MIT", "mit", "Apache-2.0", "GPL-3.0", "GPL-3.0-or-later", "GPL-3.0+", "MIT OR Apache-2.0", "MIT AND (BSD-3-Clause OR ISC)", "(MIT)", "MIT WITH x", "GPL-2.0-only WITH Classpath-exception-2.0", "LicenseRef-x", "NONE", "NOASSERTION",
             "MIT or ISC", "MIT/ISC", " MIT", "MIT ", "BSD", "Apache 2.0", "DocumentRef-a:LicenseRef-b", "MITOR ISC", "MIT  OR  ISC", "0BSD", "Zlib", "CC0-1.0", "Unlicense", "WTFPL", "MIT OR", "()", "MIT+", "X11", "MulanPSL-2.0"],
    "text": ["", " ", "x", "é"],
}


def quoted(value):
    return '"' + re.sub(r'(["\\$])', r"\\\1", value) + '"'


def label_cases(Case, rng):
    """One Dockerfile for each kind with a stage for each value, and a random change of
    each value."""
    for kind, values in LABELS.items():
        alphabet = sorted(set("".join(values)))
        changed = []
        for value in values * 12:
            for _ in range(rng.randint(1, 3)):
                at = rng.randint(0, len(value))
                value = value[:at] + rng.choice(["", rng.choice(alphabet), rng.choice(values)[:9]]) + value[at + rng.randint(0, 2):]
            changed.append(value)
        for some in (values, changed):
            text = "".join(f"FROM a:{i}\nLABEL x={quoted(v)}\n" for i, v in enumerate(some))
            yield Case(f"labels of type {kind}", ["-f", "gnu", "--require-label", f"x:{kind}", "Dockerfile"], {"Dockerfile": text.encode()})


def config_changes(rng):
    data = rng.choice([CONFIG, CONFIG, rng.choice(CONFIGS)])
    for _ in range(rng.choice([1, 1, 2, 3])):
        at = rng.randint(0, len(data))
        way = rng.randrange(4)
        if way == 0:
            data = data[:at] + rng.choice(PIECES) + data[at:]
        elif way == 1:
            data = data[:at] + data[at + rng.randint(1, 5):]
        elif way == 2:
            words = list(re.finditer(rb"[^\s:]+", data))
            if words:
                word = rng.choice(words)
                data = data[:word.start()] + rng.choice(PIECES) + data[word.end():]
        else:
            lines = data.splitlines(keepends=True)
            if lines:
                lines.insert(rng.randint(0, len(lines)), rng.choice(lines))
            data = b"".join(lines)
    return data


def cases(Case, rng, changes=900):
    out = []
    extra = {**FILES, "conf.yaml": CONFIG, "bad.yaml": b"ignored: 1\n"}
    for line in COMMAND_LINES[1:].split("\n")[:-1]:
        args = line.split()
        out.append(Case(f"command line: {line}", args, extra, stdin=SAMPLE))
    # Without the file, it's a command of Pagurus. Nothing is in `PATH`, so that it can't ask GitHub.
    for args in ["update"], ["update", "--check"]:
        out.append(Case(f"no file called update: {args}", args, {"Dockerfile": SAMPLE}, {"PATH": ""}))
    out.append(Case("a name with a space", ["with space"], extra))
    out.append(Case("an empty argument", [""], extra))
    out.append(Case("empty arguments", ["Dockerfile", ""], extra))
    out.append(Case("another locale", ["bad"], {"bad": "FROM a\nÜN x\n".encode()}, {"LC_ALL": "C"}))
    out.append(Case("options of the runtime", ["+RTS", "-s", "-RTS", "Dockerfile"], extra))
    for depth in 200, 270, 400:
        deep = b"FROM a:1\nRUN " + b"$(" * depth + b"sudo ls" + b")" * depth + b"\n"
        out.append(Case(f"a script with {depth} levels", ["Dockerfile"], {"Dockerfile": deep}))
    chain = "".join(f"f{i}() {{ f{i + 1}; }}; " for i in range(800)) + "f800() { sudo ls; }; f0"
    out.append(Case("800 functions that each call the next", ["Dockerfile"], {"Dockerfile": f"FROM a:1\nRUN {chain}\nRUN echo $a\n".encode()}))
    for words in COMPLETIONS:
        for index in {len(words) - 1, 1}:
            for more in ([], ["--bash-completion-enriched"]):
                args = ["--bash-completion-index", str(index), *more, *(x for w in words for x in ("--bash-completion-word", w))]
                out.append(Case(f"completion: {words}", args, extra))
    verbose = ["-V", "-t", "ignore", "Dockerfile"]
    for data in CONFIGS + [config_changes(rng) for _ in range(changes)]:
        out.append(Case(f"config: {data[:300]!r}", ["-V", "Dockerfile"], {"Dockerfile": SAMPLE, ".hadolint.yaml": data}))
    for env in ENVIRONMENTS:
        out.append(Case(f"environment: {env}", ["-V", "Dockerfile"], {"Dockerfile": SAMPLE}, env))
    # Where config files are found, and which wins.
    one = lambda code: f"ignored: [{code}]\n".encode()
    places = [("work", ".hadolint.yaml"), ("work", ".hadolint.yml"), ("home", ".config/hadolint.yaml"), ("home", ".config/hadolint.yml"),
              ("home", ".hadolint/hadolint.yaml"), ("home", ".hadolint/hadolint.yml"), ("home", ".hadolint/config.yaml"), ("home", ".hadolint/config.yml"),
              ("home", ".hadolint.yaml"), ("home", ".hadolint.yml"), ("home", "xdg/hadolint.yaml"), ("home", "xdg/hadolint.yml")]
    for i in range(len(places)):
        for env in ({}, {"XDG_CONFIG_HOME": "@HOME@/xdg"}, {"XDG_CONFIG_HOME": "xdg"}, {"XDG_CONFIG_HOME": ""}):
            some = places[i:]
            work = {p: one("DL3008") for w, p in some if w == "work"}
            home = {p: one("DL3015") for w, p in some if w == "home"}
            out.append(Case(f"config places from {i}", verbose, {"Dockerfile": SAMPLE, **work}, env, home=home))
    # Files that can't be read or written, and ones that aren't regular files.
    links = {"loop": "loop", "nowhere": "missing", "link": "good", "dirlink": "dir"}
    odd = {**extra, "none": GOOD, "shut/Dockerfile": GOOD}
    names = ["loop", "nowhere", "link", "dirlink", "dirlink/Dockerfile", "none", "shut/Dockerfile", "good/x", "missing/x", "dir/", "n" * 300, "d/" * 2200, ""]
    for name in names:
        for args in ([name], ["good", name, "Dockerfile"], ["-c", name, "Dockerfile"], ["-o", name, "Dockerfile"], ["-o", name, "-f", "json", "-o", "after", "Dockerfile"]):
            out.append(Case(f"file: {args}"[:200], args, odd, links=links, shut=("none", "shut")))
    # Names that aren't UTF-8, which a Mac refuses. The last one is, and looks like some of the others.
    if sys.platform != "darwin":
        for raw in b"a\xe9b", b"\xe2\x82", b"\xed\xa0\x80=", b"d\xff/\xfe", "\ufffd".encode():
            name = raw.decode("utf-8", "surrogateescape")
            files = {**extra, name: SAMPLE, "broken" + name: b"FROM a\nFOO\n", "conf" + name: one("DL3008"), "bad" + name: b"ignored: 1\n"}
            for form in "tty", "json", "checkstyle", "codeclimate", "gitlab_codeclimate", "gnu", "codacy", "sonarqube", "sarif", "junit":
                out.append(Case(f"name {name!r} as {form}", ["-f", form, name, "Dockerfile"], files))
            for args in (["missing" + name], ["broken" + name], ["-c", "conf" + name, name], ["--config=bad" + name, name], ["-o", "new" + name, name],
                         ["-f", "json", "-onew" + name, "-o", "new", name], ["--file-path-in-report", name, "-f", "checkstyle", name]):
                out.append(Case(f"name: {args}", args, files))
    for name in "/dev/stdout", "/dev/stderr", "/dev/null", "/dev/full", "/dev/fd/1":
        for args in (["-o", name, "Dockerfile"], ["-o", name, "good"], ["-f", "json", "-f", "gnu", "-o", name, "-o", "-", "Dockerfile"]):
            out.append(Case(f"file: {args}", args, extra))
    out.append(Case("a config file that can't be read", ["-V", "Dockerfile"], {**extra, ".hadolint.yaml": GOOD}, shut=(".hadolint.yaml",)))
    out.append(Case("links around as config file", ["-V", "Dockerfile"], extra, links={".hadolint.yaml": ".hadolint.yaml"}))
    out.append(Case("a link to nothing as config file", ["-V", "Dockerfile"], {**extra, ".hadolint.yml": b"ignored: [DL3008]\n"}, links={".hadolint.yaml": "missing"}))
    out.append(Case("a link to a directory as config file", ["-V", "Dockerfile"], {**extra, ".hadolint.yml": b"ignored: [DL3008]\n"}, links={".hadolint.yaml": "dir"}))
    out.append(Case("a link to a config file", ["-V", "Dockerfile"], extra, links={".hadolint.yaml": "conf.yaml"}))
    # A directory in the place of a config file.
    out.append(Case("a directory as config", verbose, {"Dockerfile": SAMPLE, ".hadolint.yaml/x": b"", ".hadolint.yml": one("DL3008")}))
    # Everything at once: the command line wins over the file, which wins over the environment.
    env = {"HADOLINT_IGNORE": "DL3006", "HADOLINT_FAILURE_THRESHOLD": "error", "HADOLINT_FORMAT": "json", "HADOLINT_REQUIRE_LABELS": "a:url,e:text",
           "HADOLINT_TRUSTED_REGISTRIES": "z,b", "HADOLINT_NOFAIL": "1", "HADOLINT_OVERRIDE_ERROR": "DL3015"}
    config = b"ignored: [DL3008]\nfailure-threshold: style\nformat: gnu\nlabel-schema: {a: text, f: text}\ntrustedRegistries: [y]\nno-fail: false\n"
    for args in ([], ["--ignore", "DL4000"], ["-t", "info"], ["-f", "tty"], ["--require-label", "a:email", "--require-label", "g:hash"], ["--no-fail"], ["--trusted-registry", "c"]):
        out.append(Case(f"all settings {args}", ["-V", *args, "Dockerfile"], {"Dockerfile": SAMPLE, ".hadolint.yaml": config}, env))
    # More than the stack would take if each one were a call.
    for end in (b"RUN x", b"", b"FROM a"):
        out.append(Case(f"ONBUILD 20000 times and then {end}", ["Dockerfile"], {"Dockerfile": b"FROM a:1\n" + b"ONBUILD " * 20_000 + end + b"\n"}))
    out += label_cases(Case, rng)
    return out
