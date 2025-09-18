import axios from "axios"
import { useState } from "react"

function App() {
  const [file, setFile] = useState(null)
  const [post, setPost] = useState("")
  const [result, setResult] = useState(null)

  const handleFile = (e) => {
    setFile(e.target.files[0])
  }

  const handleUpload = async () => {
    if (file == null) {
      return setResult({ error: "⚠️ Resume Upload Please" })
    }
    if (post === "") {
      return setResult({ error: "⚠️ Post Please" })
    }

    const formData = new FormData()
    formData.append("resume", file)
    formData.append("post", post)

    const response = await axios.post("http://localhost:5000/upload", formData)

    setResult(response.data) // JSON response from backend
  }

  return (
    <>
      <h3>Upload File</h3>
      <input type="file" accept=".pdf" onChange={handleFile} />
      <br /><br />
      <input
        type="text"
        onChange={(e) => setPost(e.target.value)}
        placeholder="Enter The Post"
      />
      <button onClick={handleUpload}>SUBMIT</button>
      <br /><br />

      {result && (
        <div style={{ textAlign: "left", border: "1px solid black", padding: "10px" }}>
          {result.error && <p>{result.error}</p>}

          {result.analysis && (
            <>
              <h4>📊 Match Score: {result.analysis.match_score}%</h4>

              <h4>✅ Matched Skills</h4>
              <ul>
                {result.analysis.matched_skills.map((skill, idx) => (
                  <li key={idx}>{skill}</li>
                ))}
              </ul>

              <h4>❌ Missing Skills</h4>
              <ul>
                {result.analysis.missing_skills.map((skill, idx) => (
                  <li key={idx}>{skill}</li>
                ))}
              </ul>

              <h4>💡 Suggestions</h4>
              <ul>
                {result.analysis.suggestions.map((s, idx) => (
                  <li key={idx}>{s}</li>
                ))}
              </ul>
            </>
          )}
        </div>
      )}
    </>
  )
}

export default App
