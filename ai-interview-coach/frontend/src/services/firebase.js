import { initializeApp } from "firebase/app";
import { 
  getAuth, 
  signInWithEmailAndPassword, 
  createUserWithEmailAndPassword, 
  signOut, 
  onAuthStateChanged
} from "firebase/auth";

export const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY || "MOCK_API_KEY",
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN || "mock-auth-domain.firebaseapp.com",
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID || "mock-project-id",
  storageBucket: import.meta.env.VITE_FIREBASE_STORAGE_BUCKET || "mock-project-id.appspot.com",
  messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID || "000000000000",
  appId: import.meta.env.VITE_FIREBASE_APP_ID || "1:000000000000:web:0000000000000000000000"
};

// Check if running in mock mode
const isMockMode = firebaseConfig.apiKey === "MOCK_API_KEY";

let app = null;
let auth = null;

if (!isMockMode) {
  try {
    app = initializeApp(firebaseConfig);
    auth = getAuth(app);
    console.log("Firebase SDK initialized successfully.");
  } catch (error) {
    console.error("Firebase SDK initialization failed, falling back to mock authentication mode.", error);
  }
} else {
  console.log("Running in local mock authentication mode. Use 'mock_token' for testing.");
}

export const signUpWithEmailAndPassword = async (email, password) => {
  if (isMockMode || !auth) {
    return new Promise((resolve) => {
      setTimeout(() => {
        const mockUser = { uid: "guest_usr", email };
        localStorage.setItem('token', 'mock_token');
        localStorage.setItem('user_email', email);
        resolve(mockUser);
      }, 600);
    });
  }

  try {
    const userCredential = await createUserWithEmailAndPassword(auth, email, password);
    const token = await userCredential.user.getIdToken();
    localStorage.setItem('token', token);
    localStorage.setItem('user_email', email);
    return userCredential.user;
  } catch (error) {
    throw new Error(error.message || "Failed to create account.");
  }
};

export const logInWithEmailAndPassword = async (email, password) => {
  if (isMockMode || !auth) {
    return new Promise((resolve) => {
      setTimeout(() => {
        const mockUser = { uid: "guest_usr", email };
        localStorage.setItem('token', 'mock_token');
        localStorage.setItem('user_email', email);
        resolve(mockUser);
      }, 600);
    });
  }

  try {
    const userCredential = await signInWithEmailAndPassword(auth, email, password);
    const token = await userCredential.user.getIdToken();
    localStorage.setItem('token', token);
    localStorage.setItem('user_email', email);
    return userCredential.user;
  } catch (error) {
    throw new Error(error.message || "Failed to log in.");
  }
};

export const logOut = async () => {
  localStorage.removeItem('token');
  localStorage.removeItem('user_email');
  
  if (isMockMode || !auth) {
    return Promise.resolve();
  }
  
  return signOut(auth);
};

export const onAuthStateChangedListener = (callback) => {
  if (isMockMode || !auth) {
    const token = localStorage.getItem('token');
    const email = localStorage.getItem('user_email');
    if (token === 'mock_token') {
      callback({ uid: "guest_usr", email });
    } else {
      callback(null);
    }
    return () => {}; // return empty unsubscribe callback
  }

  return onAuthStateChanged(auth, async (user) => {
    if (user) {
      const token = await user.getIdToken();
      localStorage.setItem('token', token);
      localStorage.setItem('user_email', user.email);
      callback(user);
    } else {
      localStorage.removeItem('token');
      localStorage.removeItem('user_email');
      callback(null);
    }
  });
};

export const getAuthToken = () => {
  return localStorage.getItem('token') || null;
};

export const isAuthenticated = () => {
  return !!getAuthToken();
};

