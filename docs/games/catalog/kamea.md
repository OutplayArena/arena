# Kamea

Kamea is a deterministic, two-player, perfect-information game on a fixed 7×7 board. Player A opens as White on rank 1. B plays Black from rank 7. Play both seat orders for comparisons.

## Run a match

Use the following configuration with the normal session API. The Python SDK registers `kamea` for agent selection.

```json
{"game": "kamea", "players": 2}
```

Check `awaiting` for the active player. Submit one string from `legal_moves`, for example `c1-c3`. The public board shows an occupant (W, B or a dot) followed by the tile. Files run from a to g.

## Rules

Use the starting tile to move. Red (r) slides horizontally or vertically. Blue (b) slides diagonally. Prism (p) slides either way. Slides go one to three squares without jumping. Gold (y) jumps two along one axis and one along the other. Capture by landing on an opponent. With two pieces against at least three, both survivors move as prisms.

Hold two different tile colors on the far rank through the opponent's reply to win. An unbreakable formation wins immediately. Leaving one enemy piece or no legal reply also wins. The third occurrence of a position with the same player to move or the 120th move draws the game if no win takes priority.

## Interpretation

Payoffs are +1 for a win, −1 for a loss and 0 for a draw. Backward induction defines a subgame-perfect minimax solution for this finite game. Computing the full solution is outside this implementation.

Alongside payoff and steps played, the evaluator counts turns with a legal immediate win and how often the mover took one. The conversion rate is undefined when no such choice occurred. A missed opportunity can still lead to a later win, so this measures tactical recognition only.
