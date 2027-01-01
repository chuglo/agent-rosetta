const STOPWORDS = new Set([
  'a', 'an', 'and', 'by', 'do', 'for', 'how', 'i', 'in', 'is', 'it', 'me', 'my', 'of', 'on', 'or',
  'so', 'that', 'the', 'this', 'to', 'what', 'when', 'with'
]);

// Weights keep any name match above any combination of matches in other fields.
const WEIGHTS = { exactName: 200, name: 100, keywords: 5, harness: 4, category: 3, desc: 2, tip: 1 };

function words(text) {
  return String(text ?? '').toLowerCase().match(/[\p{L}\p{N}]+/gu) || [];
}

export function queryTokens(query) {
  const all = words(query);
  const meaningful = all.filter(w => !STOPWORDS.has(w));
  return meaningful.length ? meaningful : all;
}

// "sessions" should find "session" and "compact" should find "compacting"; the length floor stops
// short words such as "in" from matching every longer query word.
function wordMatches(word, token) {
  return word.startsWith(token) || (word.length >= 4 && token.startsWith(word));
}

function fieldMatches(fieldWords, token) {
  return fieldWords.some(w => wordMatches(w, token));
}

export function matchesAllWords(text, query) {
  const fieldWords = words(text);
  return queryTokens(query).every(token => fieldMatches(fieldWords, token));
}

function commandFields(command, harness, categoryLabel) {
  const [name, ...args] = command.cmd.split(' ');
  return [
    [WEIGHTS.name, words(name)],
    [WEIGHTS.keywords, words([...args, ...(command.keywords || [])].join(' '))],
    [WEIGHTS.harness, words(`${harness?.name ?? ''} ${harness?.short ?? ''}`)],
    [WEIGHTS.category, words(`${command.cat} ${categoryLabel ?? ''}`)],
    [WEIGHTS.desc, words(`${command.desc} ${command.surface}`)],
    [WEIGHTS.tip, words(command.tip)]
  ];
}

function scoreCommand(command, tokens, harness, categoryLabel) {
  const fields = commandFields(command, harness, categoryLabel);
  let score = words(command.cmd.split(' ')[0]).join(' ') === tokens.join(' ') ? WEIGHTS.exactName : 0;
  for (const token of tokens) {
    const best = fields.find(([, fieldWords]) => fieldMatches(fieldWords, token));
    if (!best) return 0;
    score += best[0];
  }
  return score;
}

export function searchCommands(commands, query, { harnesses = {}, categoryLabels = {} } = {}) {
  const tokens = queryTokens(query);
  if (!tokens.length) return commands;
  return commands
    .map(c => ({ c, score: scoreCommand(c, tokens, harnesses[c.harness], categoryLabels[c.cat]) }))
    .filter(r => r.score > 0)
    .sort((a, b) => b.score - a.score)
    .map(r => r.c);
}
