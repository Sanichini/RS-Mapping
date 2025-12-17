/**
 * Cloudflare Worker Example
 * ตัวอย่าง Worker สำหรับการจัดการ requests พื้นฐาน
 */

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const path = url.pathname;
    const method = request.method;

    // CORS headers
    const corsHeaders = {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization',
    };

    // Handle preflight requests
    if (method === 'OPTIONS') {
      return new Response(null, { headers: corsHeaders });
    }

    try {
      // Route handling
      switch (path) {
        case '/':
          return handleHomeRequest(request, corsHeaders);
        
        case '/api/health':
          return handleHealthCheck(request, corsHeaders);
        
        case '/api/time':
          return handleTimeRequest(request, corsHeaders);
        
        case '/api/echo':
          return handleEchoRequest(request, corsHeaders);
        
        case '/api/env':
          return handleEnvRequest(request, env, corsHeaders);
        
        default:
          return handleNotFound(request, corsHeaders);
      }
    } catch (error) {
      return handleError(error, corsHeaders);
    }
  }
};

/**
 * Handle home request
 */
async function handleHomeRequest(request, corsHeaders) {
  const html = `
    <!DOCTYPE html>
    <html>
    <head>
      <title>Cloudflare Worker</title>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .container { max-width: 800px; margin: 0 auto; }
        h1 { color: #f6821f; }
        .endpoint { 
          background: #f5f5f5; 
          padding: 10px; 
          margin: 10px 0; 
          border-radius: 5px; 
        }
        code { background: #eee; padding: 2px 4px; border-radius: 3px; }
      </style>
    </head>
    <body>
      <div class="container">
        <h1>🚀 Cloudflare Worker</h1>
        <p>Welcome to your Cloudflare Worker!</p>
        
        <h2>Available Endpoints:</h2>
        <div class="endpoint">
          <strong>GET /api/health</strong> - Health check endpoint
        </div>
        <div class="endpoint">
          <strong>GET /api/time</strong> - Current time endpoint
        </div>
        <div class="endpoint">
          <strong>POST /api/echo</strong> - Echo request data
        </div>
        <div class="endpoint">
          <strong>GET /api/env</strong> - Environment information
        </div>
        
        <p><small>Generated at: ${new Date().toISOString()}</small></p>
      </div>
    </body>
    </html>
  `;

  return new Response(html, {
    headers: {
      'Content-Type': 'text/html',
      ...corsHeaders
    }
  });
}

/**
 * Handle health check request
 */
async function handleHealthCheck(request, corsHeaders) {
  const healthData = {
    status: 'healthy',
    timestamp: new Date().toISOString(),
    uptime: process.uptime ? process.uptime() : 'unknown',
    version: '1.0.0',
    environment: 'production'
  };

  return new Response(JSON.stringify(healthData), {
    headers: {
      'Content-Type': 'application/json',
      ...corsHeaders
    }
  });
}

/**
 * Handle time request
 */
async function handleTimeRequest(request, corsHeaders) {
  const url = new URL(request.url);
  const timezone = url.searchParams.get('tz') || 'UTC';
  
  const timeData = {
    timestamp: new Date().toISOString(),
    timezone: timezone,
    unix: Date.now(),
    iso: new Date().toISOString()
  };

  return new Response(JSON.stringify(timeData), {
    headers: {
      'Content-Type': 'application/json',
      ...corsHeaders
    }
  });
}

/**
 * Handle echo request
 */
async function handleEchoRequest(request, corsHeaders) {
  const url = new URL(request.url);
  const queryParams = Object.fromEntries(url.searchParams.entries());
  
  let body = null;
  if (request.body) {
    try {
      body = await request.json();
    } catch (e) {
      body = await request.text();
    }
  }

  const echoData = {
    method: request.method,
    url: request.url,
    headers: Object.fromEntries(request.headers.entries()),
    queryParams: queryParams,
    body: body,
    timestamp: new Date().toISOString()
  };

  return new Response(JSON.stringify(echoData, null, 2), {
    headers: {
      'Content-Type': 'application/json',
      ...corsHeaders
    }
  });
}

/**
 * Handle environment request
 */
async function handleEnvRequest(request, env, corsHeaders) {
  const envData = {
    environment: env.ENVIRONMENT || 'unknown',
    version: env.VERSION || 'unknown',
    timestamp: new Date().toISOString(),
    bindings: Object.keys(env).filter(key => !['ENVIRONMENT', 'VERSION'].includes(key))
  };

  return new Response(JSON.stringify(envData), {
    headers: {
      'Content-Type': 'application/json',
      ...corsHeaders
    }
  });
}

/**
 * Handle not found request
 */
async function handleNotFound(request, corsHeaders) {
  const notFoundData = {
    error: 'Not Found',
    message: `The requested resource ${request.url} was not found on this server.`,
    timestamp: new Date().toISOString()
  };

  return new Response(JSON.stringify(notFoundData), {
    status: 404,
    headers: {
      'Content-Type': 'application/json',
      ...corsHeaders
    }
  });
}

/**
 * Handle error
 */
async function handleError(error, corsHeaders) {
  const errorData = {
    error: 'Internal Server Error',
    message: error.message,
    timestamp: new Date().toISOString()
  };

  return new Response(JSON.stringify(errorData), {
    status: 500,
    headers: {
      'Content-Type': 'application/json',
      ...corsHeaders
    }
  });
}