export default {
  server: { proxy: { "/api": process.env.LAUNCHIQ_API_TARGET || "http://127.0.0.1:8040" } },
  build: {
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            {
              name: "charts",
              test: /node_modules[\\/](recharts|victory-vendor|d3-.*)[\\/]/,
            },
            {
              name: "react",
              test: /node_modules[\\/](react|react-dom|scheduler)[\\/]/,
            },
          ],
        },
      },
    },
  },
};
