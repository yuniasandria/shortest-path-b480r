# shortest-path-b480r

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/yuniasandria/shortest-path-b480r/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/yuniasandria/shortest-path-b480r/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast exact shortest-path solver in Python 3.13. It reads one case — N, M and Q, then M directed edges u v w with non-negative integer weights, then Q queries s t — and writes the exact minimum total weight from s to t for every query, or -1 when t is unreachable. Queries are grouped by source so each distinct source costs one bucket-Dijkstra search (circular Dial buckets when weights are small) that stops once every target asked from that source is settled. Edges are packed into single integers, distances live in timestamped arrays reused across sources, and answers stay exact Python integers however large the weights are.

## Run it

```sh
python3 main.py            # reads the case file in /input, writes /output/<id>.out
python3 main.py case.in case.out
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=yuniasandria&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
