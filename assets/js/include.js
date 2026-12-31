// The site root, two levels above this script (assets/js/).
const siteRoot = new URL("../../", document.currentScript.src);

document.addEventListener("DOMContentLoaded", function() {
    function loadComponent(id, file) {
        fetch(file)
            .then(response => {
                if (!response.ok) throw new Error("Could not load " + file + " (Status: " + response.status + ")");
                return response.text();
            })
            .then(data => {
                const element = document.getElementById(id);
                if (element) element.innerHTML = data;
            })
            .catch(error => console.error("Component load error:", error));
    }

    // Paths are relative to the site root
    loadComponent('site-header', new URL('components/header.html', siteRoot));
    loadComponent('site-footer', new URL('components/footer.html', siteRoot));
});