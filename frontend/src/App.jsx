import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import HomePage from './pages/HomePage';
import AboutProjectPage from './pages/AboutProjectPage';
import TechnologiesPage from './pages/TechnologiesPage';
import DetectorPage from './pages/DetectorPage';
import './styles/App.css'; // Your global styles

function App() {
    return (
        <Router>
            <div className="app-container"> {/* Overall app wrapper */}
                <Navbar />
                <main className="content-area"> {/* Main content area below navbar */}
                    <Routes>
                        <Route path="/" element={<HomePage />} />
                        <Route path="/about-project" element={<AboutProjectPage />} />
                        <Route path="/technologies" element={<TechnologiesPage />} />
                        <Route path="/detector" element={<DetectorPage />} />
                        {/* You can add a 404 Not Found page too */}
                        {/* <Route path="*" element={<NotFoundPage />} /> */}
                    </Routes>
                </main>
                {/* You could add a Footer component here */}
            </div>
        </Router>
    );
}

export default App;