// cast.js — one signature colour per character, identical in every shot.
export const CAST = {
  you:        { top: 'tshirt', color: '#3a6ea5', head: 'curly' },                                 // YOU — blue tee
  sam:        { top: 'hoodie', color: '#1f8a8a', head: 'ponytail' },                              // best friend Sam — teal hoodie
  samantha:   { top: 'suit', color: '#b0123a', color2: '#f2f2f2', head: 'ponytail' },             // Samantha Cole — crimson suit
  mike:       { top: 'tshirt', color: '#3fb950', head: 'none' },                                  // Mike from accounting — green tee
  dana:       { top: 'tracksuit', color: '#8a5ad6', color2: '#e8dcff', head: 'bun' },             // Dana from marketing — purple
  fiance:     { top: 'suit', color: '#9a9aa6', color2: '#f2c21a', head: 'none' },                 // Dana's fiance — grey suit
  boss:       { top: 'suit', color: '#24222c', color2: '#d64a33', face: 'glasses', head: 'none' }, // boss — dark suit, red tie
  neighbor:   { top: 'tshirt', color: '#6b5a4a', head: 'cap', headColor: '#f2c21a' },             // neighbor — yellow cap
  influencer: { top: 'dress', color: '#e84393', head: 'ponytail' },                               // influencer — magenta
  politician: { top: 'suit', color: '#1f2d4f', color2: '#3a7ae0', head: 'none' },                 // candidate — navy suit
  greg:       { top: 'jersey', color: '#ff7a1a', head: 'none' },                                  // Greg — orange jersey (runner)
  priya:      { top: 'tshirt', color: '#ff8c42', head: 'ponytail' },                              // Priya — orange
  ben:        { top: 'tshirt', color: '#8b5e3c', face: 'glasses', head: 'none' },                 // Ben — brown, glasses
  leo:        { top: 'hoodie', color: '#2bb3c0', head: 'cap', headColor: '#e84393' },             // Leo, 16 — cyan hoodie, pink cap
  grandma:    { top: 'dress', color: '#f29ac0', face: 'glasses', head: 'bun' },                   // grandma — pink dress
  rose:       { top: 'dress', color: '#a0c46a', head: 'bun' },                                    // her sister Rose — green dress
  tex:        { top: 'tshirt', color: '#4a6fa5', head: 'cap', headColor: '#c8a46a' },             // man in Texas — tan cap
};
export const outfit = (id) => CAST[id] || { top: 'none' };
