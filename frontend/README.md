# Defect Detection Frontend

A modern, responsive React frontend for the Automatic Defect Detection Website with comprehensive authentication system.

## Features

### Authentication System
- **User Registration**: Create account with First Name, Last Name, Email, Company Name, Industry Name, and Password
- **User Login**: Secure login with email and password validation
- **Password Security**: Strong password requirements with validation
- **Form Validation**: Comprehensive client-side validation for all fields
- **Error Handling**: User-friendly error messages and validation feedback

### User Interface
- **Modern Design**: Clean, professional interface with gradient backgrounds
- **Responsive Layout**: Mobile-first design that works on all devices
- **Smooth Animations**: CSS transitions and animations for better UX
- **Accessibility**: Proper focus states and semantic HTML

### Technical Features
- **React 18**: Latest React features with hooks and functional components
- **Context API**: Global state management for authentication
- **React Router**: Client-side routing with protected routes
- **Axios**: HTTP client for API communication
- **CSS Modules**: Scoped styling for components

## Project Structure

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── components/
│   │   ├── auth/
│   │   │   ├── AuthPage.js          # Main auth page container
│   │   │   ├── LoginForm.js         # Login form component
│   │   │   ├── RegisterForm.js      # Registration form component
│   │   │   ├── AuthForms.css        # Auth form styles
│   │   │   └── AuthPage.css         # Auth page layout styles
│   │   ├── common/
│   │   │   ├── LoadingSpinner.js    # Loading spinner component
│   │   │   └── LoadingSpinner.css   # Spinner styles
│   │   ├── Dashboard.js             # Main dashboard component
│   │   └── Dashboard.css            # Dashboard styles
│   ├── context/
│   │   └── AuthContext.js           # Authentication context
│   ├── services/
│   │   └── authService.js           # API service for authentication
│   ├── utils/
│   │   └── validation.js            # Form validation utilities
│   ├── App.js                       # Main app component
│   ├── App.css                      # Global app styles
│   ├── index.js                     # Application entry point
│   └── index.css                    # Global styles
├── package.json                     # Dependencies and scripts
└── README.md                        # This file
```

## Getting Started

### Prerequisites
- Node.js (version 16 or higher)
- npm or yarn package manager

### Installation

1. **Navigate to the frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm start
   ```

4. **Open your browser and navigate to:**
   ```
   http://localhost:3000
   ```

### Available Scripts

- `npm start` - Starts the development server
- `npm build` - Builds the app for production
- `npm test` - Runs the test suite
- `npm eject` - Ejects from Create React App (irreversible)

## Configuration

### Environment Variables

Create a `.env` file in the frontend directory:

```env
REACT_APP_API_URL=http://localhost:8000
```

### Backend Integration

The frontend is configured to work with a FastAPI backend running on port 8000. Make sure your backend is running and accessible at the configured API URL.

## Authentication Flow

1. **Registration Process:**
   - User fills out registration form
   - Client-side validation ensures data quality
   - Form data sent to backend API
   - User automatically logged in upon successful registration

2. **Login Process:**
   - User enters email and password
   - Credentials validated against backend
   - JWT token stored in localStorage
   - User redirected to dashboard

3. **Protected Routes:**
   - Authentication state checked on route changes
   - Unauthenticated users redirected to login
   - Authenticated users can access dashboard

## Form Validation

### Registration Form Validation
- **First Name/Last Name**: 2-50 characters, letters only
- **Email**: Valid email format
- **Company Name**: 2-100 characters
- **Industry Name**: 2-100 characters
- **Password**: 8+ characters, uppercase, lowercase, number, special character
- **Confirm Password**: Must match password

### Login Form Validation
- **Email**: Valid email format
- **Password**: Required field

## Styling and Design

- **Color Scheme**: Modern gradient backgrounds (#667eea to #764ba2)
- **Typography**: Clean, readable fonts with proper hierarchy
- **Spacing**: Consistent spacing using CSS custom properties
- **Responsive**: Mobile-first design with breakpoints at 768px and 480px
- **Animations**: Smooth transitions and hover effects

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Development Guidelines

### Code Style
- Use functional components with hooks
- Implement proper error handling
- Follow React best practices
- Use semantic HTML elements

### Component Structure
- Keep components focused and single-purpose
- Use props for component communication
- Implement proper prop validation
- Separate concerns (logic, presentation, styling)

### State Management
- Use React Context for global state
- Local state for component-specific data
- Avoid prop drilling
- Implement proper loading states

## Troubleshooting

### Common Issues

1. **Port 3000 already in use:**
   ```bash
   # Kill the process using port 3000
   lsof -ti:3000 | xargs kill -9
   ```

2. **Dependencies not installing:**
   ```bash
   # Clear npm cache
   npm cache clean --force
   # Delete node_modules and reinstall
   rm -rf node_modules package-lock.json
   npm install
   ```

3. **API connection issues:**
   - Verify backend is running
   - Check API URL in environment variables
   - Ensure CORS is properly configured on backend

## Contributing

1. Follow the existing code structure
2. Add proper error handling
3. Implement responsive design
4. Test on multiple devices
5. Update documentation as needed

## License

This project is part of the Industrial Defect Detection system. 