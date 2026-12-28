const { createServer } = require("node:http");
const next = require("next");

const dev = process.env.NODE_ENV !== "production";
const port = Number.parseInt(process.env.PORT || "3000", 10);

const app = next({ dev, port });
const handle = app.getRequestHandler();

app.prepare()
  .then(() => {
    createServer((req, res) => handle(req, res))
      .listen(port, () => {
        console.log(`Coorgle AI web listening on port ${port}`);
      });
  })
  .catch((error) => {
    console.error("Failed to start Coorgle AI web:", error);
    process.exit(1);
  });
