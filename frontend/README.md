# Instacart MBA AI Chatbot - Frontend

Modern React frontend for the Instacart MBA AI Chatbot with agentic RAG capabilities.

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ and npm/yarn
- Backend API running on http://localhost:8000

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
npm run dev
```

Visit: http://localhost:3000

### Build for Production

```bash
npm run build
```

The built files will be in `dist/` directory.

## 🎨 Features

- ✅ Modern, responsive chat interface
- ✅ Real-time messaging
- ✅ Suggestion chips for follow-up questions
- ✅ Beautiful gradient UI
- ✅ Loading states
- ✅ Error handling
- ✅ Conversation history

## 📁 Project Structure

```
frontend/
├── src/
│   ├── components/        # React components
│   │   ├── ChatInterface.tsx
│   │   ├── ChatMessage.tsx
│   │   ├── ChatInput.tsx
│   │   └── Header.tsx
│   ├── utils/             # Utilities
│   │   └── api.ts         # API client
│   ├── App.tsx
│   ├── main.tsx
│   └── index.css
├── public/
├── package.json
├── vite.config.ts
├── tsconfig.json
└── tailwind.config.js
```

## 🔧 Configuration

### API URL

Set the API URL in `.env`:

```env
VITE_API_URL=http://localhost:8000
```

## 🎯 Usage

1. Start the backend API
2. Start the frontend: `npm run dev`
3. Open http://localhost:3000
4. Start chatting!

## 💬 Example Queries

- "What are the top 10 products?"
- "Find products similar to organic coffee"
- "Show me breakfast products"
- "What time do customers order the most?"
- "Which products have high reorder rates?"

## 🎨 Tech Stack

- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Lucide React** - Icons
- **Axios** - HTTP client

## 📝 Development

### Key Components

**ChatInterface** - Main chat container
- Manages conversation state
- Handles message sending
- Loading states

**ChatMessage** - Individual message bubble
- User/Assistant styling
- Suggestion chips
- Timestamps

**ChatInput** - Message input area
- Text input with enter to send
- Send button
- Disabled states

**API Client** - Backend communication
- Axios configuration
- Request/Response handling
- Error handling

## 🎨 Styling

Uses Tailwind CSS with custom primary colors:
- Primary: Green gradient (Primary-600 to Primary-700)
- Messages: White bubbles with shadows
- User: Green (Primary-500)
- Assistant: Gray with border

## 🐛 Troubleshooting

### API Connection Errors

1. Ensure backend is running on port 8000
2. Check CORS settings in backend
3. Verify API URL in `.env`

### Build Errors

```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

## 📦 Deployment

Build the frontend:

```bash
npm run build
```

Deploy the `dist/` directory to any static hosting service:
- Vercel
- Netlify
- GitHub Pages
- AWS S3

