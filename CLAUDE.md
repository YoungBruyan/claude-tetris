# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Descripción

Tetris en JavaScript vanilla + HTML5 Canvas. Sin dependencias, sin `package.json`, sin build, sin tests ni linter. El proyecto y su UI están en español.

## Ejecutar

```bash
python3 -m http.server 8000   # luego abrir http://localhost:8000
# o simplemente: xdg-open index.html
```

No hay suite de tests: los cambios se verifican jugando en el navegador.

## Arquitectura

Tres archivos: `index.html` (DOM: `<canvas id="board">`, panel HUD, `<canvas id="next-canvas">`, overlay), `style.css` y `game.js` (toda la lógica). `game.js` es un script clásico (no módulo) con `'use strict'` y todo el estado en variables globales de nivel de módulo (`board`, `current`, `next`, `score`, `lines`, `level`, `paused`, `gameOver`, `dropInterval`, `animId`…), reinicializadas en `init()`.

Puntos clave que requieren leer varias partes:

- **Codificación de celdas**: el tablero es una matriz `ROWS × COLS` de enteros. `0` = vacía; `1–7` = tipo de pieza. Ese mismo número es el índice en `COLORS` y en `PIECES`, y las matrices de `PIECES` usan su propio índice como valor de celda. Añadir/cambiar una pieza implica mantener alineados `COLORS`, `PIECES` y el `* 7` de `randomPiece()`.
- **Colisión** (`collide`): las celdas con `y < 0` se permiten (piezas que asoman por arriba); todo movimiento/rotación/caída pasa por esta función.
- **Rotación**: `rotateCW` (transpuesta + reverso) y `tryRotate` con kicks horizontales `[0, -1, 1, -2, 2]`; no es SRS.
- **Ciclo de vida de una pieza**: `lockPiece()` → `merge()` → `clearLines()` (actualiza puntuación, nivel y `dropInterval`) → `spawn()` (si la nueva pieza colisiona al aparecer → `endGame()`).
- **Game loop**: `loop()` con `requestAnimationFrame`, acumulando `dt` en `dropAccum` hasta `dropInterval`. Pausa y game over cancelan el frame con `cancelAnimationFrame(animId)`; reanudar llama a `loop()` directamente.
- **Render**: `draw()` repinta todo cada frame (grid → tablero → ghost con alpha 0.2 → pieza actual). `drawNext()` solo se llama desde `spawn()`.
- **HUD**: `updateHUD()` escribe en el DOM; se llama tras cada tecla, en soft drop y al limpiar líneas.

## Restricciones

- Si se cambian `COLS`, `ROWS` o `BLOCK`, ajustar `width`/`height` del `<canvas id="board">` en `index.html` (`COLS × BLOCK` por `ROWS × BLOCK`). El canvas de "next" asume una caja de 4×4 celdas de 30 px (120×120).
- Mantener el proyecto sin dependencias ni paso de build salvo que se pida explícitamente.
