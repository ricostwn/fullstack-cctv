import React from 'react';
import YoloToggle from './YoloToggle';

const Footer = ({ isYoloOn, onToggle, isLoading }) => {
  return (
    <footer className="footer">
      <div className="footer-left">
        <YoloToggle 
          isYoloOn={isYoloOn}
          onToggle={onToggle}
          isLoading={isLoading}
        />
      </div>
      <div className="footer-right">
        <p>MADE BY : AQILA & AZKA</p>
      </div>
    </footer>
  );
};
export default Footer;
