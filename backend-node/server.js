const express = require("express");
const cors = require("cors");

const app = express();
app.use(cors());
app.use(express.json());

const queryRoutes = require("./routes/query");
app.use("/api", queryRoutes);

app.listen(5000, () => console.log("Node server running on port 5000"));
