import React from 'react';

const YoloToggle = ({ isYoloOn, onToggle, isLoading }) => {
  const statusText = isLoading ? 'MEMPROSES...' : (isYoloOn ? 'ON' : 'OFF');
  
  return (
    <div className="yolo-toggle-wrapper">
      <span className="yolo-toggle-label">Proses Yolo</span>
      <button 
        onClick={onToggle} 
        disabled={isLoading} 
        className="yolo-toggle-button"
        aria-label="Toggle YOLO Process"
      >
        <svg 
          className={`power-icon ${isYoloOn ? 'on' : 'off'} ${isLoading ? 'loading' : ''}`} 
          xmlns="http://www.w3.org/2000/svg" 
          viewBox="0 0 24 24" 
          fill="none" 
          strokeWidth="2.5" 
          strokeLinecap="round" 
          strokeLinejoin="round"
        >
          <path d="M12 2v10" />
          <path d="M18.4 6.6a9 9 0 1 1-12.77 0" />
        </svg>
      </button>
      <span className={`yolo-status-text ${isYoloOn ? 'on' : 'off'}`}>
        {statusText}
      </span>
    </div>
  );
};
export default YoloToggle;
