import { createTheme } from "@mui/material/styles";

export const cuppyTheme = createTheme({
  palette: {
    mode: "dark",
    primary: {
      main: "#ff9f43"
    },
    secondary: {
      main: "#4dd0a8"
    },
    background: {
      default: "#07131d",
      paper: "#122231"
    },
    text: {
      primary: "#f2f6f7",
      secondary: "#bdd2d8"
    },
    warning: {
      main: "#ffb74d"
    }
  },
  shape: {
    borderRadius: 14
  },
  typography: {
    fontFamily: "Space Grotesk, Segoe UI, sans-serif",
    h5: {
      fontWeight: 700,
      letterSpacing: "0.01em"
    },
    button: {
      fontWeight: 700,
      textTransform: "none"
    }
  },
  components: {
    MuiCssBaseline: {
      styleOverrides: {
        body: {
          margin: 0,
          minHeight: "100vh",
          background:
            "radial-gradient(circle at 20% 0%, #234744 0%, #0f2028 35%, #0b111a 100%)"
        },
        "#root": {
          minHeight: "100vh"
        }
      }
    },
    MuiCard: {
      styleOverrides: {
        root: {
          border: "1px solid rgba(255, 255, 255, 0.14)",
          background: "rgba(4, 10, 16, 0.6)",
          backdropFilter: "blur(4px)"
        }
      }
    }
  }
});
