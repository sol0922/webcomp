const COURSE_API_URL = "/api/students/list";

const COURSE_DETAIL_MAP = {
    "Full-Stack Web Development": {
        duration: "12 weeks",
        videos: 48,
        modules: 8,
        overview: "Build full-stack web applications using HTML, CSS, JavaScript, Python, and backend APIs.",
    },
    "Python for Data Science": {
        duration: "10 weeks",
        videos: 40,
        modules: 6,
        overview: "Learn Python, data analysis, visualization, and machine learning fundamentals for real-world projects.",
    },
    "Cybersecurity Essentials": {
        duration: "8 weeks",
        videos: 32,
        modules: 5,
        overview: "Understand cybersecurity fundamentals, network security, threat detection, and safe online practices.",
    },
};

function getQueryParam(name) {
    const params = new URLSearchParams(window.location.search);
    return params.get(name);
}

function renderCourseDetails(student) {
    const details = COURSE_DETAIL_MAP[student.enrolled_course] || {
        duration: "Self-paced",
        videos: "N/A",
        modules: "N/A",
        overview: "This course is tailored to your selected enrollment and provides practical learning content.",
    };

    return `
        <h2>Hi ${student.name}, you're enrolled in:</h2>
        <p class="course-title">${student.enrolled_course}</p>
        <p class="course-description">${details.overview}</p>
        <div class="course-summary-grid">
            <div class="summary-card">
                <span class="summary-label">Duration</span>
                <strong>${details.duration}</strong>
            </div>
            <div class="summary-card">
                <span class="summary-label">Video lessons</span>
                <strong>${details.videos}</strong>
            </div>
            <div class="summary-card">
                <span class="summary-label">Modules</span>
                <strong>${details.modules}</strong>
            </div>
        </div>
        <div class="course-actions">
            <a class="submit-btn" href="signup.html">Explore other courses</a>
            <a class="submit-btn secondary" href="home.html">Back to home</a>
        </div>
    `;
}

async function loadCourse() {
    const email = getQueryParam("email");
    const card = document.getElementById("courseCard");
    const message = document.getElementById("courseMessage");

    if (!email) {
        card.querySelector("h2").textContent = "No student selected";
        message.textContent = "Please login first or return to the login page.";
        return;
    }

    try {
        const response = await fetch(COURSE_API_URL);
        const data = await response.json();

        if (!response.ok) {
            card.querySelector("h2").textContent = "Unable to load course details";
            message.textContent = data.detail || "An error occurred.";
            return;
        }

        const student = data.students.find((item) => item.email === email);

        if (!student) {
            card.querySelector("h2").textContent = "Student not found";
            message.textContent = "Please register or login with a registered email.";
            return;
        }

        card.innerHTML = renderCourseDetails(student);
    } catch (error) {
        console.error("Course load error:", error);
        card.querySelector("h2").textContent = "Unable to load course details";
        message.textContent = "There was a network or server error.";
    }
}

loadCourse();
