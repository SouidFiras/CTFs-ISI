// import express from 'express';
// import path from 'path';
// import { fileURLToPath } from 'url';

// const __filename = fileURLToPath(import.meta.url);
// const __dirname = path.dirname(__filename);
// const app = express();
// const PORT = 80;

// // Middleware to parse JSON bodies
// app.use(express.json());

// // --- MOCK DATABASE (Server Side) ---
// const MOCK_DB = [
//   { id: 1, title: "It's All in the Game - Football for Dummies", summary: "There are two types of people in the world...", image: "⚽", secret: false },
//   { id: 2, title: "Open Sans - I love You", summary: "I never thought this could happen to me...", image: "❤️", secret: false },
//   { id: 3, title: "ADMIN_BACKUP_CODES", summary: "RESTRICTED ACCESS.", a8f3x: "CTF{gr4phql_id0r_schema_leak_success}", image: "🔒", secret: true },
//   { id: 4, title: "The Digital Fairytale", summary: "Once upon a time in a land of zeros and ones...", image: "🧚", secret: false },
//   { id: 5, title: "Perseverance", summary: "To coin a famous phrase - life is suffering.", image: "🏔️", secret: false },
//   { id: 7, title: "Coffee Break Chronicles", summary: "A developer's guide to the perfect brew...", image: "☕", secret: false },
//   { id: 9, title: "Midnight Debugging", summary: "Tales from the trenches of production incidents...", image: "🌙", secret: false }
// ];

// // Track suspicious activity (optional, for logging)
// const suspiciousPatterns = new Map();

// function logSuspiciousActivity(ip, pattern) {
//   if (!suspiciousPatterns.has(ip)) {
//     suspiciousPatterns.set(ip, []);
//   }
//   suspiciousPatterns.get(ip).push({ pattern, timestamp: Date.now() });
//   console.log(`[SUSPICIOUS] ${ip}: ${pattern}`);
// }

// // Add security headers with subtle hints
// app.use((req, res, next) => {
//   res.setHeader('X-Powered-By', 'GraphQL/v2.0-beta');
//   res.setHeader('X-Debug-Build', 'v2024.01.15-dev');
//   next();
// });

// // --- GRAPHQL ENDPOINT ---
// app.post('/graphql/v1', (req, res) => {
//   const { query } = req.body;
//   const clientIp = req.ip;
  
//   if (!query) {
//     return res.status(400).json({ errors: [{ message: "Query is required" }] });
//   }

//   const normalizedQuery = query.replace(/\s+/g, ' ').trim();

//   // Detect and block introspection attempts
//   if (normalizedQuery.includes("__schema") || 
//       normalizedQuery.includes("__type") || 
//       normalizedQuery.includes("__Type") ||
//       normalizedQuery.includes("__Field") ||
//       normalizedQuery.includes("IntrospectionQuery")) {
//     logSuspiciousActivity(clientIp, "introspection_attempt");
//     return res.json({ 
//       errors: [{ 
//         message: "Introspection is disabled.",
//         extensions: { code: "FORBIDDEN" }
//       }] 
//     });
//   }

//   // 1. Handle "getAllBlogPosts"
//   if (normalizedQuery.includes("getAllBlogPosts")) {
//     return res.json({
//       data: {
//         getAllBlogPosts: MOCK_DB.filter(post => !post.secret).map(p => ({
//           id: p.id,
//           title: p.title,
//           summary: p.summary,
//           image: p.image
//         }))
//       }
//     });
//   }

//   // 2. Handle "getBlogPost(id: X)"
//   const singlePostMatch = normalizedQuery.match(/getBlogPost\s*\(\s*id\s*:\s*(\d+)\s*\)/);
  
//   if (singlePostMatch) {
//     const requestedId = parseInt(singlePostMatch[1]);
//     const post = MOCK_DB.find(p => p.id === requestedId);

//     // Generic error for non-existent posts - no information disclosure
//     if (!post) {
//       return res.json({ 
//         errors: [{ 
//           message: "Resource not found.",
//           extensions: { code: "NOT_FOUND" }
//         }] 
//       });
//     }

//     // Secret posts also return generic error - no hints!
//     if (post.secret) {
//       logSuspiciousActivity(clientIp, `access_attempt_restricted_id_${requestedId}`);
      
//       // Check if they're requesting the secret field
//       const requestingSecretField = normalizedQuery.includes("a8f3x");
      
//       if (requestingSecretField) {
//         // They found the field name! Return the flag
//         return res.json({
//           data: {
//             getBlogPost: {
//               id: post.id,
//               title: post.title,
//               summary: post.summary,
//               a8f3x: post.a8f3x
//             }
//           }
//         });
//       }
      
//       // Otherwise, just return generic error
//       return res.json({ 
//         errors: [{ 
//           message: "Resource not found.",
//           extensions: { code: "NOT_FOUND" }
//         }] 
//       });
//     }

//     // For normal posts, return standard fields
//     return res.json({
//       data: {
//         getBlogPost: {
//           id: post.id,
//           title: post.title,
//           summary: post.summary,
//           image: post.image
//         }
//       }
//     });
//   }

//   return res.json({ 
//     errors: [{ 
//       message: "Invalid query syntax.",
//       extensions: { code: "GRAPHQL_PARSE_FAILED" }
//     }] 
//   });
// });

// // --- HIDDEN DEBUG ENDPOINT ---
// // Discoverable through robots.txt and directory bruteforcing
// app.post('/api/debug/graphql-schema', (req, res) => {
//   const { adminToken } = req.body;
  
//   // Token can be found in legacy-admin.js file
//   if (adminToken !== "dev_debug_2024") {
//     return res.status(403).json({ 
//       error: "Invalid debug token",
//       hint: "Check legacy files for authentication credentials"
//     });
//   }

//   // Return the schema with the obfuscated field name
//   res.json({
//     schema: {
//       types: [
//         {
//           name: "BlogPost",
//           fields: [
//             { name: "id", type: "Int!", description: "Unique identifier" },
//             { name: "title", type: "String!", description: "Post title" },
//             { name: "summary", type: "String!", description: "Post summary" },
//             { name: "image", type: "String", description: "Emoji representation" },
//             { name: "a8f3x", type: "String", description: "🔒 Restricted field - admin access only" }
//           ]
//         }
//       ],
//       queries: [
//         { name: "getAllBlogPosts", returnType: "[BlogPost!]!" },
//         { name: "getBlogPost", args: [{ name: "id", type: "Int!" }], returnType: "BlogPost" }
//       ]
//     }
//   });
// });

// // --- ROBOTS.TXT WITH HINTS ---
// app.get('/robots.txt', (req, res) => {
//   res.type('text/plain');
//   res.send(`User-agent: *
// Disallow: /admin/
// Disallow: /api/debug/
// Allow: /

// # Debug endpoints are restricted to internal use only
// # Token rotation scheduled for Q1 2024
// # Last updated: 2024-01-15
// `);
// });

// // --- SECURITY.TXT ---
// app.get('/.well-known/security.txt', (req, res) => {
//   res.type('text/plain');
//   res.send(`Contact: security@graphseclabs.example
// Expires: 2025-12-31T23:59:59.000Z
// Preferred-Languages: en

// # Internal notes (remove before production):
// # - Legacy debug endpoints pending removal
// # - GraphQL introspection disabled in production
// # - Check /assets/legacy-admin.js for cleanup tasks
// `);
// });

// // --- LEGACY ADMIN FILE WITH TOKEN ---
// app.get('/assets/legacy-admin.js', (req, res) => {
//   res.type('application/javascript');
//   res.send(`/**
//  * Legacy Admin Panel Module
//  * @deprecated This file is scheduled for removal
//  * @version 1.0.0-beta
//  * @author DevOps Team
//  */

// // TODO: Remove before production deployment
// // INTERNAL: Debug token for schema endpoint access
// // Current token: dev_debug_2024
// // Schema debug endpoint: POST /api/debug/graphql-schema
// // Requires: { "adminToken": "dev_debug_2024" }

// (function() {
//   'use strict';
  
//   console.log('[DEPRECATED] Legacy admin module loaded');
//   console.warn('This module will be removed in next release');
  
//   // Old authentication logic - no longer used
//   window.legacyAuth = {
//     debugMode: true,
//     apiVersion: '2.0-beta',
//     schemaEndpoint: '/api/debug/graphql-schema'
//   };
  
//   // ... rest of deprecated admin functionality
// })();
// `);
// });

// // --- SERVE STATIC FILES ---
// // Serve the built React files from 'dist'
// app.use(express.static(path.join(__dirname, 'dist')));

// // Handle client-side routing, return all requests to index.html
// app.get('*', (req, res) => {
//   res.sendFile(path.join(__dirname, 'dist', 'index.html'));
// });

// app.listen(PORT, () => {
//   console.log(`Server running on port ${PORT}`);
//   console.log(`GraphQL endpoint: http://localhost:${PORT}/graphql/v1`);
//   console.log(`Remember to check robots.txt for important information!`);
// });


import express from 'express';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const app = express();
const PORT = 80;

// Middleware to parse JSON bodies
app.use(express.json());

// --- MOCK DATABASE (Server Side) ---
const MOCK_DB = [
  { id: 1, title: "It's All in the Game - Football for Dummies", summary: "There are two types of people in the world...", image: "⚽", secret: false },
  { id: 2, title: "Open Sans - I love You", summary: "I never thought this could happen to me...", image: "❤️", secret: false },
  
  // =========================================================
  // 👇 YOUR FLAG IS HERE 👇
  // =========================================================
  { 
    id: 3, 
    title: "ADMIN_BACKUP_CODES", 
    summary: "RESTRICTED ACCESS.", 
    a8f3x: "CTF{gr4phql_id0r_schema_leak_success}", // <--- EDIT THIS STRING TO CHANGE THE FLAG
    image: "🔒", 
    secret: true 
  },
  // =========================================================

  { id: 4, title: "The Digital Fairytale", summary: "Once upon a time in a land of zeros and ones...", image: "🧚", secret: false },
  { id: 5, title: "Perseverance", summary: "To coin a famous phrase - life is suffering.", image: "🏔️", secret: false },
  { id: 7, title: "Coffee Break Chronicles", summary: "A developer's guide to the perfect brew...", image: "☕", secret: false },
  { id: 9, title: "Midnight Debugging", summary: "Tales from the trenches of production incidents...", image: "🌙", secret: false }
];

// Track suspicious activity (optional, for logging)
const suspiciousPatterns = new Map();

function logSuspiciousActivity(ip, pattern) {
  if (!suspiciousPatterns.has(ip)) {
    suspiciousPatterns.set(ip, []);
  }
  suspiciousPatterns.get(ip).push({ pattern, timestamp: Date.now() });
  console.log(`[SUSPICIOUS] ${ip}: ${pattern}`);
}

// Add security headers with subtle hints
app.use((req, res, next) => {
  res.setHeader('X-Powered-By', 'GraphQL/v2.0-beta');
  res.setHeader('X-Debug-Build', 'v2024.01.15-dev');
  next();
});

// --- GRAPHQL ENDPOINT ---
app.post('/graphql/v1', (req, res) => {
  const { query } = req.body;
  const clientIp = req.ip;
  
  if (!query) {
    return res.status(400).json({ errors: [{ message: "Query is required" }] });
  }

  const normalizedQuery = query.replace(/\s+/g, ' ').trim();

  // Detect and block introspection attempts
  if (normalizedQuery.includes("__schema") || 
      normalizedQuery.includes("__type") || 
      normalizedQuery.includes("__Type") ||
      normalizedQuery.includes("__Field") ||
      normalizedQuery.includes("IntrospectionQuery")) {
    logSuspiciousActivity(clientIp, "introspection_attempt");
    return res.json({ 
      errors: [{ 
        message: "Introspection is disabled.",
        extensions: { code: "FORBIDDEN" }
      }] 
    });
  }

  // 1. Handle "getAllBlogPosts"
  if (normalizedQuery.includes("getAllBlogPosts")) {
    return res.json({
      data: {
        getAllBlogPosts: MOCK_DB.filter(post => !post.secret).map(p => ({
          id: p.id,
          title: p.title,
          summary: p.summary,
          image: p.image
        }))
      }
    });
  }

  // 2. Handle "getBlogPost(id: X)"
  const singlePostMatch = normalizedQuery.match(/getBlogPost\s*\(\s*id\s*:\s*(\d+)\s*\)/);
  
  if (singlePostMatch) {
    const requestedId = parseInt(singlePostMatch[1]);
    const post = MOCK_DB.find(p => p.id === requestedId);

    // Generic error for non-existent posts - no information disclosure
    if (!post) {
      return res.json({ 
        errors: [{ 
          message: "Resource not found.",
          extensions: { code: "NOT_FOUND" }
        }] 
      });
    }

    // Secret posts also return generic error - no hints!
    if (post.secret) {
      logSuspiciousActivity(clientIp, `access_attempt_restricted_id_${requestedId}`);
      
      // Check if they're requesting the secret field
      // NOTE: If you change the field name 'a8f3x' in MOCK_DB, you must change it here too!
      const requestingSecretField = normalizedQuery.includes("a8f3x");
      
      if (requestingSecretField) {
        // They found the field name! Return the flag
        return res.json({
          data: {
            getBlogPost: {
              id: post.id,
              title: post.title,
              summary: post.summary,
              a8f3x: post.a8f3x
            }
          }
        });
      }
      
      // Otherwise, just return generic error
      return res.json({ 
        errors: [{ 
          message: "Resource not found.",
          extensions: { code: "NOT_FOUND" }
        }] 
      });
    }

    // For normal posts, return standard fields
    return res.json({
      data: {
        getBlogPost: {
          id: post.id,
          title: post.title,
          summary: post.summary,
          image: post.image
        }
      }
    });
  }

  return res.json({ 
    errors: [{ 
      message: "Invalid query syntax.",
      extensions: { code: "GRAPHQL_PARSE_FAILED" }
    }] 
  });
});

// --- HIDDEN DEBUG ENDPOINT ---
// Discoverable through robots.txt and directory bruteforcing
app.post('/api/debug/graphql-schema', (req, res) => {
  const { adminToken } = req.body;
  
  // Token can be found in legacy-admin.js file
  if (adminToken !== "dev_debug_2024") {
    return res.status(403).json({ 
      error: "Invalid debug token",
      hint: "Check legacy files for authentication credentials"
    });
  }

  // Return the schema with the obfuscated field name
  // NOTE: If you change 'a8f3x' in MOCK_DB, change it here too!
  res.json({
    schema: {
      types: [
        {
          name: "BlogPost",
          fields: [
            { name: "id", type: "Int!", description: "Unique identifier" },
            { name: "title", type: "String!", description: "Post title" },
            { name: "summary", type: "String!", description: "Post summary" },
            { name: "image", type: "String", description: "Emoji representation" },
            { name: "a8f3x", type: "String", description: "🔒 Restricted field - admin access only" }
          ]
        }
      ],
      queries: [
        { name: "getAllBlogPosts", returnType: "[BlogPost!]!" },
        { name: "getBlogPost", args: [{ name: "id", type: "Int!" }], returnType: "BlogPost" }
      ]
    }
  });
});

// --- ROBOTS.TXT WITH HINTS ---
app.get('/robots.txt', (req, res) => {
  res.type('text/plain');
  res.send(`User-agent: *
Disallow: /admin/
Disallow: /api/debug/
Allow: /

# Debug endpoints are restricted to internal use only
# Token rotation scheduled for Q1 2024
# Last updated: 2024-01-15
`);
});

// --- SECURITY.TXT ---
app.get('/.well-known/security.txt', (req, res) => {
  res.type('text/plain');
  res.send(`Contact: security@graphseclabs.example
Expires: 2025-12-31T23:59:59.000Z
Preferred-Languages: en

# Internal notes (remove before production):
# - Legacy debug endpoints pending removal
# - GraphQL introspection disabled in production
# - Check /assets/legacy-admin.js for cleanup tasks
`);
});

// --- LEGACY ADMIN FILE WITH TOKEN ---
app.get('/assets/legacy-admin.js', (req, res) => {
  res.type('application/javascript');
  res.send(`/**
 * Legacy Admin Panel Module
 * @deprecated This file is scheduled for removal
 * @version 1.0.0-beta
 * @author DevOps Team
 */

// TODO: Remove before production deployment
// INTERNAL: Debug token for schema endpoint access
// Current token: dev_debug_2024
// Schema debug endpoint: POST /api/debug/graphql-schema
// Requires: { "adminToken": "dev_debug_2024" }

(function() {
  'use strict';
  
  console.log('[DEPRECATED] Legacy admin module loaded');
  console.warn('This module will be removed in next release');
  
  // Old authentication logic - no longer used
  window.legacyAuth = {
    debugMode: true,
    apiVersion: '2.0-beta',
    schemaEndpoint: '/api/debug/graphql-schema'
  };
  
  // ... rest of deprecated admin functionality
})();
`);
});

// --- SERVE STATIC FILES ---
// Serve the built React files from 'dist'
app.use(express.static(path.join(__dirname, 'dist')));

// Handle client-side routing, return all requests to index.html
app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, 'dist', 'index.html'));
});

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
  console.log(`GraphQL endpoint: http://localhost:${PORT}/graphql/v1`);
  console.log(`Remember to check robots.txt for important information!`);
});