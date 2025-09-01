const express = require("express");
const crypto = require("crypto");

const app = express();
const port = 3000;

app.use(express.json());

app.post("/generateHash", (req, res) => {
    const { query_id, user, auth_date } = req.body;

    if (!query_id || !user || !auth_date) {
        return res.status(400).send("Invalid input data");
    }

    const userStr = JSON.stringify(user);

    const str = `query_id=${query_id}&user=${encodeURIComponent(userStr)}&auth_date=${auth_date}`;

    const initData = new URLSearchParams(str);
    initData.sort();
    initData.delete("hash");

    const dataToCheck = [...initData.entries()]
        .map(([key, value]) => `${key}=${value}`)
        .join("\n");

    
    const secretKey = crypto
        .createHmac("sha256", process.env.SECRET_KEY || "placeholder_secret")
        .update("placeholder_secret")
        .digest();

    const hash = crypto
        .createHmac("sha256", secretKey)
        .update(dataToCheck)
        .digest("hex");

    res.send({
        query_id,
        user,
        auth_date,
        hash,
    });
});

app.listen(port, () => {
    console.log(`Hash generation service running on port ${port}`);
});
