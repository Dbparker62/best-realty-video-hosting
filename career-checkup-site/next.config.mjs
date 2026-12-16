const backendOrigin = process.env.BACKEND_URL ?? "https://api.bestacademyofrealestate.com"

/** @type {import('next').NextConfig} */
export default {
  async rewrites() {
    return [
      {
        source: "/api/agent-career-assessment/:path*",
        destination: `${backendOrigin.replace(/\/$/, "")}/agent-career-assessment/:path*`,
      },
    ]
  },
}
