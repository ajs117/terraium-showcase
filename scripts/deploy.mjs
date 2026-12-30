// Publishes site/ into the public site repo (ajs117.github.io) under /Terraium/,
// the same way the other apps there are deployed.
//
//   npm run deploy                    # uses your local git credentials
//   DEPLOY_TOKEN=... npm run deploy   # CI: a token with write access to the site repo
import { execFileSync } from 'node:child_process';
import { cpSync, existsSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';

const SITE_REPO = process.env.SITE_REPO ?? 'github.com/ajs117/ajs117.github.io.git';
const SITE_BRANCH = process.env.SITE_BRANCH ?? 'main';
const SITE_DIR = process.env.SITE_DIR ?? 'Terraium';

const site = resolve('site');
if (!existsSync(join(site, 'index.html'))) {
  console.error("site/index.html not found. Run this from the repository's root.");
  process.exit(1);
}

const token = process.env.DEPLOY_TOKEN;
const url = token ? `https://x-access-token:${token}@${SITE_REPO}` : `https://${SITE_REPO}`;
const git = (args, cwd) => execFileSync('git', args, { cwd, stdio: 'inherit' });
let sha = 'local';
try { sha = execFileSync('git', ['rev-parse', '--short', 'HEAD']).toString().trim(); } catch { /* not a repo */ }

const tmp = mkdtempSync(join(tmpdir(), 'terraium-deploy-'));
try {
  console.log(`Cloning ${SITE_REPO} (${SITE_BRANCH})…`);
  git(['clone', '--depth', '1', '--branch', SITE_BRANCH, url, tmp]);
  const target = join(tmp, SITE_DIR);
  rmSync(target, { recursive: true, force: true });
  cpSync(site, target, { recursive: true });
  if (!existsSync(join(tmp, '.nojekyll'))) writeFileSync(join(tmp, '.nojekyll'), '');
  git(['add', '-A'], tmp);
  try {
    git(['-c', 'user.name=Terraium deploy', '-c', 'user.email=deploy@users.noreply.github.com', 'commit', '-m', `Deploy Terraium ${sha}`], tmp);
  } catch {
    console.log('Nothing changed; already deployed.');
    process.exit(0);
  }
  git(['push', 'origin', `HEAD:${SITE_BRANCH}`], tmp);
  console.log(`Deployed to https://ajs117.github.io/${SITE_DIR}/`);
} finally {
  rmSync(tmp, { recursive: true, force: true });
}
