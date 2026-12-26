import { defineConfig } from 'vitepress';
import { downloads } from '../pages.mjs';
import { codeThemes, codeLabels } from './code-theme.mjs';

const pageLikeDownloads = new Set(downloads.filter(file => /\.(jsonl|py)$/.test(file)).map(file => `/downloads/${file}`));

export default defineConfig({
  srcDir: '.generated',
  title: 'Zils Docs',
  description: 'Understand Zils and integrate decision models. Starting paths for developers, miners, validators and researchers.',
  lang: 'en-US',
  cleanUrls: true,
  // VitePress treats .jsonl and .py as page URLs; check.mjs validates these actual files.
  ignoreDeadLinks: [url => pageLikeDownloads.has(url)],
  appearance: true,
  markdown: {
    theme: codeThemes,
    codeCopyButtonTitle: 'Copy code',
    config: codeLabels,
  },
  sitemap: { hostname: 'https://docs.zils.ai' },
  head: [
    ['link', { rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' }],
    ['link', { rel: 'preload', href: '/fonts/grenze-gotisch-zils.woff2', as: 'font', type: 'font/woff2', crossorigin: '' }],
    ['meta', { name: 'theme-color', content: '#5140b9' }],
    ['meta', { property: 'og:site_name', content: 'Zils Docs' }],
    ['meta', { property: 'og:type', content: 'website' }],
  ],
  transformHead({ pageData }) {
    const route = pageData.relativePath.replace(/(?:index)?\.md$/, '');
    return [['link', { rel: 'canonical', href: `https://docs.zils.ai/${route}` }]];
  },
  themeConfig: {
    siteTitle: false,
    nav: [
      { text: 'Start here', link: '/' },
      { text: 'Developers', link: '/getting-started/quickstart' },
      { text: 'Changelog', link: '/changelog' },
      { text: 'Research', link: '/research/' },
      { text: 'zils.ai', link: 'https://zils.ai' },
    ],
    search: { provider: 'local' },
    outline: { level: [2, 3], label: 'On this page' },
    socialLinks: [{ icon: 'github', link: 'https://github.com/ooo-hq/zils-docs' }],
    sidebar: [
      { text: 'Start here', items: [
        { text: 'What is Zils?', link: '/' },
        { text: 'Fit Zils into your application', link: '/getting-started/ecosystem' },
        { text: 'How decision models work', link: '/getting-started/decisions' },
        { text: 'Pricing & limits', link: '/getting-started/pricing' },
        { text: "What's available", link: '/getting-started/roadmap' },
      ] },
      { text: 'Choose your path', items: [
        { text: 'Developers: first decision', link: '/getting-started/quickstart' },
        { text: 'Miners: commit a model body', link: '/operations/soup' },
        { text: 'Miners: train customer jobs', link: '/operations/customer-jobs' },
        { text: 'Validators: score bodies', link: '/operations/validators' },
        { text: 'Learn & research', link: '/research/getting-started' },
      ] },
      { text: 'Build with Zils', items: [
        { text: 'SDKs, CLI and MCP', link: '/sdks/overview' },
        { text: 'Zils Primitives · SDK', link: '/sdks/primitives' },
        { text: 'Rank options · SDK', link: '/sdks/ranking' },
        { text: 'Learning gateway', link: '/getting-started/learning-gateway' },
        { text: 'Send images with a decision', link: '/api/images' },
        { text: 'API reference & bulk jobs', link: '/api/reference' },
        { text: 'Pay with gamma (Bittensor)', link: '/api/gamma' },
      ] },
      { text: 'Models & source', collapsed: true, items: [
        { text: 'z3 model line', link: '/getting-started/models' },
        { text: 'Repositories & contributions', link: '/getting-started/repositories' },
      ] },
      { text: 'Work with your data', items: [
        { text: 'Prepare a dataset', link: '/training/data' },
        { text: 'Understand the result', link: '/training/results' },
        { text: 'Train from the CLI', link: '/training/cli' },
        { text: 'Move from OpenAI fine-tuning', link: '/training/openai-migration' },
        { text: 'Train on images', link: '/training/images' },
        { text: 'Training workflow', link: '/training/shared-queue' },
        { text: 'Model versions & upgrades', link: '/training/versions' },
      ] },
      { text: 'Miner & validator operations', collapsed: true, items: [
        { text: 'Soup pool', link: '/operations/soup' },
        { text: 'Train customer jobs', link: '/operations/customer-jobs' },
        { text: 'Zils Outcomes', link: '/operations/current' },
        { text: 'Train a soup body', link: '/operations/miner-tuning' },
        { text: 'Miner terms', link: '/operations/miner-terms' },
        { text: 'Fleet miners', link: '/operations/fleet-miners' },
        { text: 'Register on Bittensor', link: '/operations/bittensor-registration' },
        { text: 'Testnet rehearsal fleet', link: '/operations/testnet' },
      ] },
      { text: 'Research record', collapsed: true, items: [
        { text: 'Results & evidence', link: '/research/' },
        { text: 'Tuned open models & B300', link: '/research/open-models' },
        { text: 'Experiment history', link: '/research/experiment-history' },
        { text: 'Public JevBench comparison', link: '/research/jevbench' },
        { text: 'Learning gateway test', link: '/research/learning-gateway-test' },
        { text: "Catching GitLab's hidden AI instructions", link: '/research/gitlab-ai-context' },
        { text: 'Product matching', link: '/research/commerce' },
        { text: 'Commerce reproduction', link: '/research/commerce-reproduction' },
        { text: 'Queued training pilot', link: '/research/queue-pilot' },
        { text: 'Verified testnet round', link: '/research/testnet-round' },
      ] },
    ],
  },
});
