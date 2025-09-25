function uploadImage() {
    const fileInput = document.getElementById('file');
    const preview = document.getElementById('preview');
    const scanButton = document.getElementById('scan-button');
    const feedback = document.getElementById('upload-feedback');
    const result = document.getElementById('result');

    if (!fileInput.files[0]) {
        feedback.innerHTML = '<p style="color: red;">Please select a file.</p>';
        return;
    }

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    
    // Preview the image
    const reader = new FileReader();
    reader.onload = function(e) {
        preview.innerHTML = `<img src="${e.target.result}" alt="Uploaded Image" class="preview-image"><p>Ready to Scan...</p>`;
        scanButton.disabled = false;
    };
    reader.readAsDataURL(fileInput.files[0]);
    
    // Handle scan button click
    scanButton.onclick = function() {
        preview.innerHTML = `<p><span class="pokeball-spin"></span> Scanning...</p>`;
        feedback.innerHTML = '';
        result.innerHTML = '';

        fetch('/predict', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            preview.innerHTML = '';
            if (data.error) {
                feedback.innerHTML = `<p style="color: red;">Error: ${data.error}</p>`;
            } else {
                let entry = `
                    <h2>${data.name} (Confidence: ${(data.confidence * 100).toFixed(2)}%)</h2>
                    <div class="pokedex-entry">
                        <img src="${data.image_url}" alt="${data.name}">
                        <div>
                            <h3>Description</h3>
                            <p>${data.description}</p>
                            <h3>Type</h3>
                            <p>${data.type.join(' & ')}</p>
                            <h3>Location</h3>
                            <p>${data.location}</p>
                            <h3>Evolutions</h3>
                            <p>${data.evolutions.join(' → ')}</p>
                        </div>
                    </div>
                `;
                result.innerHTML = entry;
            }
        })
        .catch(error => {
            feedback.innerHTML = `<p style="color: red;">Error: ${error}</p>`;
            preview.innerHTML = '';
        });
    };
}

// Drag and Drop functionality
const uploadArea = document.getElementById('upload-area');
const uploadTrigger = document.getElementById('upload-trigger');

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
        document.getElementById('file').files = e.dataTransfer.files;
        uploadImage();
    } else {
        document.getElementById('upload-feedback').innerHTML = '<p style="color: red;">Please drop an image file.</p>';
    }
});

uploadTrigger.addEventListener('click', () => {
    document.getElementById('file').click();
});

document.getElementById('file').addEventListener('change', uploadImage);