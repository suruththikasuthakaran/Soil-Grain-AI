import { createContext, useContext } from 'react';

const AppContext = createContext(null);

/** Reserved provider for future application-wide UI state. */
export function AppProvider({ children }) {
  return <AppContext.Provider value={{}}>{children}</AppContext.Provider>;
}

export function useAppContext() {
  return useContext(AppContext);
}
