const LOGIN_API_URL = "/api/students/login";

const handleLogin = async () => {
    const email = document.getElementById("loginEmail").value;
    const password = document.getElementById("loginPassword").value;
    const feedback = document.getElementById("loginFeedback");

    if (!feedback) {
        console.error("Login feedback element not found.");
        return;
    }

    feedback.className = "feedback-message";
    feedback.textContent = "Signing you in...";

    try {
        console.log("Login submit:", { email, password });
        const response = await fetch(LOGIN_API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ email, password })
        });

        console.log("Login response status:", response.status);
        const result = await response.json();

        if (response.ok) {
            const queryEmail = encodeURIComponent(email);
            window.location.href = `/course.html?email=${queryEmail}`;
            return;
        }

        feedback.classList.add("error");
        feedback.textContent = result.detail || "Login failed.";
    } catch (error) {
        console.error("Login request error:", error);
        feedback.classList.add("error");
        feedback.textContent = "Unable to connect to the server.";
    }
};

window.addEventListener("DOMContentLoaded", () => {
    const loginButton = document.getElementById("loginButton");

    if (!loginButton) {
        console.error("Login button not found.");
        return;
    }

    loginButton.addEventListener("click", handleLogin);
});
