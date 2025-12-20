import React, { useState } from 'react';

const ImageUpload = () => {
    const [file, setFile] = useState(null);
    const [date, setDate] = useState('2025-09-02');

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
    };

    const handleUpload = () => {
        if (!file) {
            alert('Please select a file first!');
            return;
        }

        const formData = new FormData();
        formData.append('files', file);
        formData.append('date', date);

        fetch('http://127.0.0.1:8000/api/upload', {
            method: 'POST',
            body: formData,
        })
        .then(response => response.json())
        .then(data => {
            alert(`Successfully uploaded ${data.levels_extracted} levels.`);
            // Optionally, refresh the levels list after upload
            window.location.reload(); 
        })
        .catch(error => {
            console.error('Error uploading file:', error);
            alert('Error uploading file!');
        });
    };

    return (
        <div>
            <h2>Upload Image</h2>
            <input type="date" value={date} onChange={e => setDate(e.target.value)} />
            <input type="file" onChange={handleFileChange} />
            <button onClick={handleUpload}>Upload</button>
        </div>
    );
};

export default ImageUpload;
