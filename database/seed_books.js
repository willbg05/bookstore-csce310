const seedBooks = [
  // Title, authors, ISBN, price in cents, available copies
  ["Signals at Dawn", "Mira Vale", "9780000000019", 1895, 8],
  ["Signals After Dark", "Owen Reed", "9780000000026", 2450, 3],
  ["The Quiet Circuit", "Mira Vale", "9780000000033", 1299, 1],
  ["The Last Crossing", "June Signals", "9780000000040", 1500, 4],
  ["Reading the River", "Nora Finch and Owen Reed", "9780000000057", 2100, 6],
  ["A Map of Winter", "Iris Lane", "9780000000064", 1695, 0]
];

const writes = seedBooks.map(([title, authors, isbn, price_cents, copies_available]) => ({
  updateOne: {
    filter: { isbn },
    update: { $setOnInsert: { title, authors, isbn, price_cents, copies_available } },
    upsert: true
  }
}));

printjson(db.books.bulkWrite(writes));