import React from 'react';
import { Outlet } from 'react-router-dom';

// Login/Register pages handle their own full-screen layout
// AuthLayout is just a transparent pass-through
export const AuthLayout: React.FC = () => {
  return <Outlet />;
};
