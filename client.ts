type Answer = {
  status: "answered" | "insufficient_evidence" | "model_unavailable";
  answer: string;
  source_id: string | null;
};

const question = process.argv.slice(2).join(" ");
if (!question) throw new Error("Pass a policy question as an argument.");

const response = await fetch("http://127.0.0.1:8000/ask", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ question }),
});
if (!response.ok) throw new Error(`API request failed with HTTP ${response.status}`);
const answer: Answer = await response.json();
console.log(JSON.stringify(answer, null, 2));
