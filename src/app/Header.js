import React from 'react';
import { NavLink } from 'react-router-dom';
import logoPS from '../assets/logo_PS.png';
import logoPemkot from '../assets/logo_Pemkot.png';

const Header = () => {
  return (
    <header className="header">
      <div className="header-brand">
        <img src={logoPS} alt="Logo Pantau Semar" className="logo" />
        <div className="separator"></div>
        <img src={logoPemkot} alt="Logo Pemkot" className="logo" />
        <h1 className="header-title">Pantau Semar</h1>
      </div>
      <nav className="header-nav">
        <NavLink to="/" className={({ isActive }) => isActive ? "nav-button active" : "nav-button"}>
          Dashboard
        </NavLink>
        <NavLink to="/analysis" className={({ isActive }) => isActive ? "nav-button active" : "nav-button"}>
          Analisis
        </NavLink>
      </nav>
    </header>
  );
};
export default Header;
