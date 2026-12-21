# Kamea

## Objective

A opens as White on rank 1. B starts as Black on rank 7. Win by occupying two different tile colors on the far rank through the opponent's reply. An unbreakable formation wins immediately. Leaving the opponent one piece or no legal move also wins.

## Required Tool Flow

Read `get_game_state` before moving. Only act when your seat appears in `awaiting`. Choose one of the current `legal_moves` and call `submit_action` once. Wait for the other seat before acting again. When the phase is complete, read `get_results`.

## Action Format

Use one coordinate string in the allocation field. The opening move `{"allocation":"c1-c3"}` slides a white piece two squares.

## Rules

The board lists ranks 7 through 1. W, B or a dot shows the occupant. The second character identifies the tile. Start on r to slide straight, b to slide diagonally or p to slide either way. Slides go one to three squares without jumping. From y jump two squares on one axis and one on the other. Capture by landing on an enemy piece. Two survivors against three or more enemies move as prisms. The third occurrence of a position with the same player to move or 120 individual moves draws the game when no win takes precedence.
