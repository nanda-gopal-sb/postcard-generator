// Four A6 landscape postcards on A4: page 1 is the fronts, page 2 the backs.
// Data comes from postcards.py via `--input cards=<json>`.

#let cards = json(bytes(sys.inputs.cards))

#set page(paper: "a4", flipped: true, margin: 0mm)
#set text(size: 11pt)

#let front(card) = grid(
  columns: 100%,
  rows: (1fr, 14mm),
  row-gutter: 3mm,
  image(card.image, width: 100%, height: 100%, fit: "contain"),
  align(center + horizon, text(card.caption)),
)

#let rule-stroke = 0.6pt + luma(120)

#let back() = {
  // Centre divider
  place(top + center, line(angle: 90deg, length: 100%, stroke: rule-stroke))

  // Stamp box
  place(top + right, rect(width: 22mm, height: 20mm, stroke: rule-stroke)[
    #set align(center + horizon)
    #text(size: 8pt, fill: luma(140))[STAMP]
  ])

  // Address lines
  for i in range(4) {
    place(
      top + right,
      dy: 55mm + i * 7mm,
      line(length: 62mm, stroke: rule-stroke),
    )
  }
}

// 2 x 2 grid; each cell is one A6 card with a 6mm inner margin.
#let sheet(cells) = grid(
  columns: (50%, 50%),
  rows: (50%, 50%),
  ..cells.map(c => block(width: 100%, height: 100%, inset: 6mm, c)),
)

#let cut-stroke = (paint: luma(80), thickness: 0.6pt, dash: "dashed")

#let cut-guides() = {
  place(top + center, line(angle: 90deg, length: 100%, stroke: cut-stroke))
  place(horizon + left, line(length: 100%, stroke: cut-stroke))
}

// Fronts
#cut-guides()
#sheet(cards.map(front))
#pagebreak()

// Backs (all identical, so they line up whichever way the printer flips)
#cut-guides()
#sheet(range(cards.len()).map(_ => back()))
