# The same-mode pairs' direction, read on the tuning set

Each row's picked point beside the other row's, on this row's five tuning files. `quantity`: the mean over the files of the weighted improvement over the boot default, as a fraction of it. `tied`: the cell's best point does not beat it by the floor on any term of any file.

## ml-train

### `ml-train/true` — 1 of 754 points tied with the best (`mlfq-s100000-b5000000-q3-x2-c0.275`)

| point | quantity | tied |
|---|---|---|
| picked: `mlfq-s100000-b5000000-q3-x2-c0.275` | 0.440 | True |
| the other row's: `mlfq-s100000-b5000000-q3-x2-c0.725` | 0.389 | False |

| term (entity, aggregate, weight) | picked | the other row's |
|---|---|---|
| editor p99 1.000000 | 0.663 | 0.584 |
| hog turnaround 0.500000 | -0.007 | -0.001 |

The picked configuration at each cap: 0.05: 0.424*, 0.275: 0.440, 0.5: 0.402*, 0.725: 0.389*, 0.95: 0.387*, none: 0.420* (`*`: beaten by the best by the floor).

### `ml-train/false` — 1 of 754 points tied with the best (`mlfq-s100000-b5000000-q3-x2-c0.725`)

| point | quantity | tied |
|---|---|---|
| picked: `mlfq-s100000-b5000000-q3-x2-c0.725` | 0.765 | True |
| the other row's: `mlfq-s100000-b5000000-q3-x2-c0.275` | 0.754 | False |

| term (entity, aggregate, weight) | picked | the other row's |
|---|---|---|
| editor p99 1.000000 | 0.765 | 0.754 |

The picked configuration at each cap: 0.05: 0.753*, 0.275: 0.754*, 0.5: 0.742*, 0.725: 0.765, 0.95: 0.737*, none: 0.715* (`*`: beaten by the best by the floor).

## transcode

### `transcode/true` — 1 of 754 points tied with the best (`mlfq-s50000-b200000-q3-x2-c0.275`)

| point | quantity | tied |
|---|---|---|
| picked: `mlfq-s50000-b200000-q3-x2-c0.275` | 0.470 | True |
| the other row's: `mlfq-s50000-b200000-q3-x2-c0.5` | 0.448 | False |

| term (entity, aggregate, weight) | picked | the other row's |
|---|---|---|
| video-editor p99 1.000000 | 0.754 | 0.686 |
| batch turnaround 0.500000 | -0.096 | -0.029 |

The picked configuration at each cap: 0.05: 0.466*, 0.275: 0.470, 0.5: 0.448*, 0.725: -7.196*, 0.95: -5.093*, none: -5.092* (`*`: beaten by the best by the floor).

### `transcode/false` — 1 of 754 points tied with the best (`mlfq-s50000-b200000-q3-x2-c0.5`)

| point | quantity | tied |
|---|---|---|
| picked: `mlfq-s50000-b200000-q3-x2-c0.5` | 0.872 | True |
| the other row's: `mlfq-s50000-b200000-q3-x2-c0.275` | 0.727 | False |

| term (entity, aggregate, weight) | picked | the other row's |
|---|---|---|
| video-editor p99 1.000000 | 0.872 | 0.727 |

The picked configuration at each cap: 0.05: 0.855*, 0.275: 0.727*, 0.5: 0.872, 0.725: -1.823*, 0.95: -1.264*, none: -1.192* (`*`: beaten by the best by the floor).

## render

### `render/true` — 1 of 754 points tied with the best (`lottery-s50000-w0.6775-cnone`)

| point | quantity | tied |
|---|---|---|
| picked: `lottery-s50000-w0.6775-cnone` | 0.055 | True |
| the other row's: `lottery-s100000-w0.9-c0.95` | -0.045 | False |

| term (entity, aggregate, weight) | picked | the other row's |
|---|---|---|
| editor p99 1.000000 | 0.000 | -0.155 |
| bulk turnaround 0.500000 | 0.166 | 0.175 |

The picked configuration at each cap: 0.725: 0.036*, 0.95: 0.055*, none: 0.055 (`*`: beaten by the best by the floor).

### `render/false` — 1 of 754 points tied with the best (`lottery-s100000-w0.9-c0.95`)

| point | quantity | tied |
|---|---|---|
| picked: `lottery-s100000-w0.9-c0.95` | 0.517 | True |
| the other row's: `lottery-s50000-w0.6775-cnone` | 0.305 | False |

| term (entity, aggregate, weight) | picked | the other row's |
|---|---|---|
| editor p99 1.000000 | 0.517 | 0.305 |

The picked configuration at each cap: 0.95: 0.517, none: 0.468* (`*`: beaten by the best by the floor).

## mail

### `mail/true` — 754 of 754 points tied with the best (`mlfq-s500-b10000-q3-x2-cnone`)

| point | quantity | tied |
|---|---|---|
| picked: `mlfq-s10000-b100000-q3-x2-cnone` | 0.000 | True |
| the other row's: `lottery-s100000-w0.9-cnone` | 0.000 | True |

| term (entity, aggregate, weight) | picked | the other row's |
|---|---|---|
| mailer p99 1.000000 | 0.000 | 0.000 |

The picked configuration at each cap: 0.05: 0.000, 0.275: 0.000, 0.5: 0.000, 0.725: 0.000, 0.95: 0.000, none: 0.000 (`*`: beaten by the best by the floor).

### `mail/false` — 1 of 754 points tied with the best (`lottery-s100000-w0.9-cnone`)

| point | quantity | tied |
|---|---|---|
| picked: `lottery-s100000-w0.9-cnone` | 0.066 | True |
| the other row's: `mlfq-s10000-b100000-q3-x2-cnone` | 0.000 | False |

| term (entity, aggregate, weight) | picked | the other row's |
|---|---|---|
| mailer p99 1.000000 | 0.066 | 0.000 |

The picked configuration at each cap: 0.95: 0.062*, none: 0.066 (`*`: beaten by the best by the floor).

## photo

### `photo/true` — 754 of 754 points tied with the best (`mlfq-s500-b10000-q3-x2-cnone`)

| point | quantity | tied |
|---|---|---|
| picked: `mlfq-s10000-b100000-q3-x2-cnone` | 0.000 | True |
| the other row's: `lottery-s50000-w0.9-cnone` | 0.000 | True |

| term (entity, aggregate, weight) | picked | the other row's |
|---|---|---|
| photo-editor p99 1.000000 | 0.000 | 0.000 |

The picked configuration at each cap: 0.05: 0.000, 0.275: 0.000, 0.5: 0.000, 0.725: 0.000, 0.95: 0.000, none: 0.000 (`*`: beaten by the best by the floor).

### `photo/false` — 1 of 754 points tied with the best (`lottery-s50000-w0.9-cnone`)

| point | quantity | tied |
|---|---|---|
| picked: `lottery-s50000-w0.9-cnone` | 0.369 | True |
| the other row's: `mlfq-s10000-b100000-q3-x2-cnone` | 0.000 | False |

| term (entity, aggregate, weight) | picked | the other row's |
|---|---|---|
| photo-editor p99 1.000000 | 0.369 | 0.000 |

The picked configuration at each cap: 0.95: 0.080*, none: 0.369 (`*`: beaten by the best by the floor).

## video-edit

### `video-edit/true` — 754 of 754 points tied with the best (`mlfq-s500-b10000-q3-x2-cnone`)

| point | quantity | tied |
|---|---|---|
| picked: `mlfq-s10000-b100000-q3-x2-cnone` | 0.000 | True |
| the other row's: `lottery-s100000-w0.9-cnone` | 0.000 | True |

| term (entity, aggregate, weight) | picked | the other row's |
|---|---|---|
| editor p99 1.000000 | 0.000 | 0.000 |

The picked configuration at each cap: 0.05: 0.000, 0.275: 0.000, 0.5: 0.000, 0.725: 0.000, 0.95: 0.000, none: 0.000 (`*`: beaten by the best by the floor).

### `video-edit/false` — 1 of 754 points tied with the best (`lottery-s100000-w0.9-cnone`)

| point | quantity | tied |
|---|---|---|
| picked: `lottery-s100000-w0.9-cnone` | 0.640 | True |
| the other row's: `mlfq-s10000-b100000-q3-x2-cnone` | 0.000 | False |

| term (entity, aggregate, weight) | picked | the other row's |
|---|---|---|
| editor p99 1.000000 | 0.640 | 0.000 |

The picked configuration at each cap: 0.95: 0.396*, none: 0.640 (`*`: beaten by the best by the floor).

