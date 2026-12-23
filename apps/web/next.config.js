/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  swcMinify: true,
  internationalization: {
    locales: ['en', 'pt-BR'],
    defaultLocale: 'en',
  },
};

module.exports = nextConfig;
