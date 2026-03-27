import React, { useState, useEffect } from 'react';

export default function App() {
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  
  // Fetch all public blog posts on component mount
  useEffect(() => {
    const fetchPosts = async () => {
      try {
        const response = await fetch('/graphql/v1', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            query: `query { 
              getAllBlogPosts { 
                id 
                title 
                summary 
                image 
              } 
            }`
          }),
        });
        
        const result = await response.json();
        
        if (result.data && result.data.getAllBlogPosts) {
          setPosts(result.data.getAllBlogPosts);
        } else if (result.errors) {
          console.error("GraphQL errors:", result.errors);
        }
      } catch (error) {
        console.error("Failed to fetch posts:", error);
      } finally {
        setLoading(false);
      }
    };
    
    fetchPosts();
  }, []);

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 font-sans selection:bg-purple-500 selection:text-white">
      {/* Header */}
      <header className="border-b border-slate-700 bg-slate-800/50 backdrop-blur-md sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-purple-600 rounded-lg flex items-center justify-center font-bold text-white">
              G
            </div>
            <span className="font-bold text-lg tracking-tight">GraphSec Labs</span>
          </div>
          
          <nav className="flex items-center gap-6 text-sm">
            <a href="#" className="text-slate-400 hover:text-white transition-colors">
              Blog
            </a>
            <a href="#" className="text-slate-400 hover:text-white transition-colors">
              About
            </a>
            <a href="#" className="text-slate-400 hover:text-white transition-colors">
              Contact
            </a>
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-6xl mx-auto p-6">
        <div className="animate-in fade-in duration-500">
          {/* Page Header */}
          <div className="flex justify-between items-end mb-8">
            <div>
              <h1 className="text-3xl font-bold mb-2">Latest Insights</h1>
              <p className="text-slate-400">
                Published posts by the GraphSec team. Exploring security, development, and technology.
              </p>
            </div>
            <div className="text-sm text-slate-500">
              {posts.length} {posts.length === 1 ? 'post' : 'posts'}
            </div>
          </div>

          {/* Loading State */}
          {loading && (
            <div className="flex items-center justify-center py-12">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-500"></div>
            </div>
          )}

          {/* Posts Grid */}
          {!loading && posts.length > 0 && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {posts.map((post) => (
                <article 
                  key={post.id} 
                  className="bg-slate-800 border border-slate-700 rounded-xl overflow-hidden hover:border-slate-600 transition-all duration-300 group"
                >
                  {/* Post Image/Emoji */}
                  <div className="h-48 bg-gradient-to-br from-slate-700 to-slate-800 flex items-center justify-center text-6xl group-hover:scale-105 transition-transform duration-500">
                    {post.image}
                  </div>
                  
                  {/* Post Content */}
                  <div className="p-6">
                    <div className="flex justify-between items-start mb-3">
                      <h2 className="text-xl font-bold text-white group-hover:text-purple-400 transition-colors">
                        {post.title}
                      </h2>
                      <span className="text-xs text-slate-500 bg-slate-700/50 px-2 py-1 rounded">
                        #{post.id}
                      </span>
                    </div>
                    
                    <p className="text-slate-400 text-sm leading-relaxed mb-4">
                      {post.summary}
                    </p>
                    
                    <a 
                      href="#" 
                      className="text-purple-400 text-sm font-medium hover:text-purple-300 inline-flex items-center gap-1 group/link"
                      onClick={(e) => e.preventDefault()}
                    >
                      Read full story 
                      <span className="group-hover/link:translate-x-1 transition-transform">→</span>
                    </a>
                  </div>
                </article>
              ))}
            </div>
          )}

          {/* Empty State */}
          {!loading && posts.length === 0 && (
            <div className="text-center py-12">
              <div className="text-4xl mb-4">📭</div>
              <h3 className="text-xl font-semibold mb-2">No posts found</h3>
              <p className="text-slate-400">Check back later for new content!</p>
            </div>
          )}
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800 mt-12 py-8">
        <div className="max-w-6xl mx-auto px-4 text-center text-slate-500 text-sm">
          <p>© 2024 GraphSec Labs. All rights reserved.</p>
          <p className="mt-2">
            <a href="/robots.txt" className="hover:text-slate-400 transition-colors">Site Map</a>
            {' • '}
            <a href="/.well-known/security.txt" className="hover:text-slate-400 transition-colors">Security</a>
            {' • '}
            <a href="#" className="hover:text-slate-400 transition-colors">Privacy Policy</a>
          </p>
        </div>
      </footer>

    </div>
  );
}
