// Serves the public Supabase settings to the static page, so nothing is hardcoded in the repo.
// Set SUPABASE_URL and SUPABASE_ANON_KEY in the Vercel project's environment variables.
// The anon key is designed to be public: row level security on study_progress protects the data.
module.exports = function handler(req, res) {
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'public, max-age=300');
  var url = process.env.SUPABASE_URL || '';
  var anonKey = process.env.SUPABASE_ANON_KEY || process.env.SUPABASE_PUBLISHABLE_KEY || '';
  res.status(200).send(JSON.stringify(url && anonKey ? { url: url.replace(/\/rest\/v1\/?$/, '').replace(/\/$/, ''), anonKey: anonKey } : { url: null, anonKey: null }));
};
