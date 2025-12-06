function analyzeReviews() {
    const url = document.getElementById("url").value;
    const resultDiv = document.getElementById("result");
    const loadingDiv = document.getElementById("loading");

    if (!url) {
        resultDiv.innerHTML = "<p style='color: red;'>⚠ Please enter a valid product URL.</p>";
        return;
    }

    resultDiv.innerHTML = "";
    loadingDiv.style.display = "block";

  fetch("http://10.148.23.82:5000/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url: url })
})

    .then(response => response.json())
    .then(data => {
        loadingDiv.style.display = "none";

        if (data.error) {
            resultDiv.innerHTML = `<p style='color: red;'>⚠ ${data.error}</p>`;
        } else {
            let html = "<h2>Analysis Results</h2>";
            
            // Product Summary Section
            if (data.summary) {
                html += `
                    <div class="summary-section">
                        <h3>📊 Product Summary</h3>
                        <div class="summary-container">
                            <div class="pros-section">
                                <h4>✅ Pros</h4>
                                <ul>
                                    ${data.summary.pros.map(pro => `<li>${pro}</li>`).join('')}
                                </ul>
                            </div>
                            <div class="cons-section">
                                <h4>❌ Cons</h4>
                                <ul>
                                    ${data.summary.cons.map(con => `<li>${con}</li>`).join('')}
                                </ul>
                            </div>
                        </div>
                        <div class="recommendation-section">
                            <h4>🛒 Purchase Recommendation</h4>
                            <p>${data.summary.recommendation}</p>
                        </div>
                    </div>
                `;
            }
            
            // Reviews Section
            html += "<h3>📝 Individual Reviews</h3><div class='review-container'>";

            data.reviews.forEach(review => {
                const predictionClass = review.Prediction === "Real (Original)" ? "review-prediction real" : "review-prediction fake";

                html += `
                    <div class="review-card">
                        <p><strong>Review:</strong> ${review.Review}</p>
                        <p><strong>Rating:</strong> ⭐ ${review.Rating}</p>
                        <p class="${predictionClass}">
                            <strong>Prediction:</strong> ${review.Prediction}
                        </p>
                    </div>
                `;
            });

            html += "</div>";
            resultDiv.innerHTML = html;
        }
    })
    .catch(error => {
        loadingDiv.style.display = "none";
        resultDiv.innerHTML = "<p style='color: red;'>⚠ Error processing request.</p>";
    });
}
