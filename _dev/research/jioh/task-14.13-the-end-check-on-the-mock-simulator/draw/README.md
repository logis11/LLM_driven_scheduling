# The draw of the end check's files

Made on 2027-01-01, before any condition was run on the files, for sub-tasks 14.13 and 14.14 alike (`_dev/docs/spec/jioh/task-14.13-the-end-check-on-the-mock-simulator.md`, decisions 3 to 7).

| File | Holds |
|---|---|
| `draw.py` | the rule, and the program that draws by it; `draw.py --check` draws again and holds the two files below to it |
| `draw.json` | the index's SHA-256, the number of the attempt taken, what each refused attempt lacked, the 33 situations by shape, the 66 files |
| `files.txt` | the 66 files, one a line |

## The rule

- Three situations of each of the eleven shapes, and both files of each, the one with nothing else open and the one with every other application open behind: 33 situations, 66 files.
- The seed is made from the SHA-256 of `dataset/build.index.json` as committed (`e2d0edb7076b…`, the commit `4a279fc4`), the words "end check" and the number of the attempt, 0 the first. In an attempt each situation of a shape is given the SHA-256 of the seed, the shape and its own name, and the three with the least are the shape's.
- The attempts are made in order, and the first in which each of the eight applications in front and each of the twenty job entries appears at least once is the draw.

## The draw

Attempt 59. The 59 attempts before it each lacked an application or a job entry, and `draw.json` names which.

Among the 33 situations an application is in front in 18: the video call, Kdenlive and mpv in three each, VS Code, Writer, Chrome and Thunderbird in two each, GIMP in one. The job entries: the snap's refresh in nine situations, the package lists' refresh, the upgrade a timer starts and the build typed in a terminal in five each, the scheduled backup in four, and each of the other fifteen in one to three.

## What it is not

It is not a simple random sample. It leans to variety: every application and every job entry is in it, where a draw with no condition holds every one of them in 0.3 % of 20,000 draws (the spec, its preamble). The estimate of cost made from these files carries that. The rule is a minimum — every value at least once (`ammann-compass94`, `grindal-stvr05` in `docs/references.md`) — and says nothing of combinations of an application and a job, nor that the draw is enough.

## What was run before it

- One file, `writer--build-terminal--open`, was run on the mock simulator with no model asked: under the Linux default with its two solo runs, and under `llm_nice` with the tests' hand-written answerer, one asking. It is not among the 66.
- The harness's suite runs eight files of the dataset to the end on the mock simulator, with the hand-written answerer and no model (`harness/Makefile`, `FILES`; sub-task 14.11). Four of the eight are among the 66: `writer--alone`, `code--alone`, `code--open` and `none--package-lists--alone`.
