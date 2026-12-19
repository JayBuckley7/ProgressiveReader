import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";
import path from "path";
import fs from "node:fs";
import { ocrRuntimePlugin } from './ocrRuntimePlugin';

// Vite copies public/ verbatim, even files ignored by Git.
const privateAsset = /^(?:\..*|env.*\.(?:json|ya?ml).*|.*(?:credentials|secret|service[-_]?account|adminsdk|gha-creds|-sa-key).*\.json.*|.*\.(?:pem|key|env|p12|pfx|bak|backup|zip|tar|tgz|tar\.gz|sqlite|db)|secrets|backups|snapshots|archives)$/i;

function checkPublicAssets(directory: string) {
  for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
    if (entry.isSymbolicLink() || (entry.name !== '.well-known' && privateAsset.test(entry.name))) {
      throw new Error('Remove private files or symbolic links from the public asset directory');
    }
    if (entry.isDirectory()) checkPublicAssets(path.join(directory, entry.name));
  }
}

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  checkPublicAssets(path.resolve(__dirname, "public"));
  // Determine backend URL based on environment
  const getBackendUrl = () => {
    // Check for explicit environment variable first
    if (process.env.VITE_BACKEND_URL) {
      return process.env.VITE_BACKEND_URL;
    }

    // Environment-specific defaults
    switch (mode) {
      case 'production':
        // In production, assume API is served from same origin (Cloud Run)
        return '';
      case 'development':
      default:
        // Default to local Flask server
        return 'http://localhost:5000';
    }
  };

  const backendUrl = getBackendUrl();
  const needsProxy = backendUrl && backendUrl !== '';

  return {
    plugins: [react(), ocrRuntimePlugin()],
    // Dynamic import.meta.env reads include every exposed variable in the bundle.
    envPrefix: [],
    define: Object.fromEntries(Object.entries(loadEnv(mode, path.resolve(__dirname, '..'), 'VITE_'))
      .filter(([name]) => /^(VITE_(CLERK_PUBLISHABLE_KEY|GAPI_KEY|LOG_LEVEL|FLAG_FEATURE_(CLIPBOARD|READER|VOCABULARY|ADMIN)_FEATUREFOLDER|TEST_READER_(SETTINGS_URL|(PDFS?|EPUB)_(URL|TITLE|VERSION))))$/.test(name))
      .map(([name, value]) => [`import.meta.env.${name}`, JSON.stringify(value)])),
    envDir: '../', // Load .env from project root instead of frontend directory
    resolve: {
      alias: {
        "kuromoji": path.resolve(__dirname, "node_modules/kuromoji/build/kuromoji.js"),
        "~": path.resolve(__dirname, "./src"),
        "@app": path.resolve(__dirname, "./src/app"),
        "@core": path.resolve(__dirname, "./src/core"),
        "@features": path.resolve(__dirname, "./src/features"),
        "@shared": path.resolve(__dirname, "./src/shared"),
        "@integrations": path.resolve(__dirname, "./src/integrations"),
      },
    },
    server: {
      port: 5173,
      strictPort: true,
      fs: {
        allow: [__dirname],
        deny: ['**/.env*', '**/env*.json*', '**/*credentials*.json*', '**/*secret*.json*',
          '**/*.{crt,pem,key,p12,pfx}', '**/.git/**'],
      },
      ...(needsProxy && {
        proxy: {
          '/api': {
            target: backendUrl,
            changeOrigin: true,
            secure: false,
          },
          '/drive': {
            target: backendUrl,
            changeOrigin: true,
            secure: false,
          },
          '/metadata': {
            target: backendUrl,
            changeOrigin: true,
            secure: false,
          },
        },
      }),
      // Allow various hosts for different environments
      allowedHosts: [
        'localhost',
        '127.0.0.1',
        '.ngrok-free.app',
        '.ngrok.io'
      ]
    }
  };
});
