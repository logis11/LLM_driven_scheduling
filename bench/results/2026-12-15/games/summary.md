# Reweighting against fixed (CFS, every task at 100)

Each cell is the condition's value; ▲ better than fixed, ▼ worse, = within 1 %. Lower is better for latency, miss rate, turnaround and switches; higher for background CPU. `random` is the mean over its seeds.

## Files improved against fixed

| condition | fg delay better | worse | fg contended p99 better | worse | miss rate better | worse | bg CPU lower |
|---|---|---|---|---|---|---|---|
| focus | 5 | 2 | 4 | 3 | 0 | 0 | 0 |
| random | 3 | 4 | 3 | 4 | 0 | 2 | 3 |
| mlfq | 0 | 7 | 0 | 7 | 0 | 5 | 0 |
| llm | 6 | 1 | 6 | 1 | 0 | 0 | 0 |

## c1-gaming

| condition | fg delay s | fg contended p99 µs | fg wake p99 µs | all wake p99 µs | miss rate | bg CPU s | turnaround s | switches |
|---|---|---|---|---|---|---|---|---|
| fixed | 0.01015 | 5182 | 36 | 8619 | 0 | 52.677 | – | 70018 |
| focus | 0.006538 ▲ | 1095 ▲ | 0 ▲ | 8617 = | 0 = | 52.674 = | – | 69848 = |
| random | 0.00390133 ▲ | 804.667 ▲ | 9 ▲ | 9254.33 ▼ | 0 = | 52.6233 = | – | 68380 ▲ |
| mlfq | 0.032521 ▼ | 10203 ▼ | 48 ▼ | 1087 ▲ | 0 = | 52.884 = | – | 72873 ▼ |
| llm | 0.000417 ▲ | 417 ▲ | 0 ▲ | 13293 ▼ | 0 = | 52.522 = | – | 66015 ▲ |

## c2-p2a

| condition | fg delay s | fg contended p99 µs | fg wake p99 µs | all wake p99 µs | miss rate | bg CPU s | turnaround s | switches |
|---|---|---|---|---|---|---|---|---|
| fixed | 0.275239 | 1056 | 958 | 5835 | 0 | 807.485 | 793.139 | 111826 |
| focus | 0.639193 ▼ | 2047 ▼ | 1879 ▼ | 7578 ▼ | 0 = | 807.801 = | 793.452 = | 106040 ▲ |
| random | 1.70801 ▼ | 4927 ▼ | 4232.33 ▼ | 6658.67 ▼ | 0 = | 797.904 ▼ | 782.491 ▲ | 109897 ▲ |
| mlfq | 10.2578 ▼ | 30737 ▼ | 29229 ▼ | 8215 ▼ | 0.050164 ▼ | 807.554 = | 792.978 = | 98457 ▲ |
| llm | 0.001015 ▲ | 23 ▲ | 0 ▲ | 11844 ▼ | 0 = | 809.123 = | 795.35 = | 96479 ▲ |

## c2-p2a-idle

| condition | fg delay s | fg contended p99 µs | fg wake p99 µs | all wake p99 µs | miss rate | bg CPU s | turnaround s | switches |
|---|---|---|---|---|---|---|---|---|
| fixed | 0.011168 | 95 | 38 | 7754 | 0 | 809.403 | 795.443 | 105232 |
| focus | 0.000952 ▲ | 27 ▲ | 0 ▲ | 6542 ▲ | 0 = | 809.408 = | 795.441 = | 103486 ▲ |
| random | 0.007281 ▲ | 64.3333 ▲ | 12.6667 ▲ | 6067.67 ▲ | 0 = | 809.409 = | 795.549 = | 106283 = |
| mlfq | 0.021707 ▼ | 229 ▼ | 72 ▼ | 1000 ▲ | 0 = | 809.737 = | 795.547 = | 109532 ▼ |
| llm | 0.000782 ▲ | 13 ▲ | 0 ▲ | 11672 ▼ | 0 = | 809.136 = | 795.361 = | 96660 ▲ |

## c2-p2b

| condition | fg delay s | fg contended p99 µs | fg wake p99 µs | all wake p99 µs | miss rate | bg CPU s | turnaround s | switches |
|---|---|---|---|---|---|---|---|---|
| fixed | 0.249582 | 1055 | 930 | 10073 | 0 | 106.686 | 50.045 | 110076 |
| focus | 0.62013 ▼ | 2043 ▼ | 1930 ▼ | 9576 ▲ | 0 = | 107.004 = | 50.36 = | 103413 ▲ |
| random | 1.70888 ▼ | 4788 ▼ | 3119.67 ▼ | 10883.7 ▼ | 0 = | 99.3223 ▼ | 42.751 ▲ | 99973 ▲ |
| mlfq | 12.6956 ▼ | 34995 ▼ | 32548 ▼ | 20496 ▼ | 0.05711 ▼ | 106.372 = | 49.493 ▲ | 94999 ▲ |
| llm | 0.001068 ▲ | 22 ▲ | 0 ▲ | 14624 ▼ | 0 = | 108.334 ▲ | 51.891 ▼ | 96411 ▲ |

## c3-evening

| condition | fg delay s | fg contended p99 µs | fg wake p99 µs | all wake p99 µs | miss rate | bg CPU s | turnaround s | switches |
|---|---|---|---|---|---|---|---|---|
| fixed | 12.8808 | 4516 | 4314 | 8953 | 0.000735 | 230.294 | – | 226889 |
| focus | 9.58893 ▲ | 5093 ▼ | 4963 ▼ | 9316 ▼ | 0.000735 = | 230.296 = | – | 226002 = |
| random | 13.6413 ▼ | 3481.33 ▲ | 3417.67 ▲ | 10534 ▼ | 0.00545333 ▼ | 230.297 = | – | 205853 ▲ |
| mlfq | 192.094 ▼ | 72209 ▼ | 66840 ▼ | 84720 ▼ | 0.468678 ▼ | 233.831 ▲ | – | 56546 ▲ |
| llm | 20.5433 ▼ | 6841 ▼ | 6841 ▼ | 4516 ▲ | 0.000735 = | 230.296 = | – | 182266 ▲ |

## c4-gaming

| condition | fg delay s | fg contended p99 µs | fg wake p99 µs | all wake p99 µs | miss rate | bg CPU s | turnaround s | switches |
|---|---|---|---|---|---|---|---|---|
| fixed | 0.271091 | 1144 | 1019 | 8957 | 0 | 53.718 | – | 71752 |
| focus | 0.225135 ▲ | 1129 ▲ | 1017 = | 8869 = | 0 = | 53.711 = | – | 71534 = |
| random | 1.57804 ▼ | 9883.33 ▼ | 2034.33 ▼ | 9796.33 ▼ | 0.017778 ▼ | 53.7473 = | – | 73041 ▼ |
| mlfq | 6.31044 ▼ | 28285 ▼ | 22949 ▼ | 17596 ▼ | 0.028333 ▼ | 53.855 = | – | 68457 ▲ |
| llm | 0.000371 ▲ | 0 ▲ | 0 ▲ | 13423 ▼ | 0 = | 53.541 = | – | 67126 ▲ |

## c7-gaming

| condition | fg delay s | fg contended p99 µs | fg wake p99 µs | all wake p99 µs | miss rate | bg CPU s | turnaround s | switches |
|---|---|---|---|---|---|---|---|---|
| fixed | 0.577631 | 1151 | 1151 | 11423 | 0 | 49.492 | 50.604 | 33968 |
| focus | 0.467751 ▲ | 1106 ▲ | 1106 ▲ | 10574 ▲ | 0 = | 49.492 = | 50.604 = | 33761 = |
| random | 0.441364 ▲ | 1639.67 ▼ | 1639.67 ▼ | 6520 ▲ | 0 = | 38.3653 ▼ | 39.4393 ▲ | 29784.3 ▲ |
| mlfq | 16.7157 ▼ | 30788 ▼ | 30509 ▼ | 27129 ▼ | 0.178143 ▼ | 49.164 = | 50.27 = | 18820 ▲ |
| llm | 0.00086 ▲ | 0 ▲ | 0 ▲ | 14170 ▼ | 0 = | 49.465 = | 50.582 = | 31254 ▲ |

