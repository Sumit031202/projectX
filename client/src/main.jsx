import React from 'react'
import ReactDOM from 'react-dom/client'
import { createBrowserRouter, RouterProvider, Link, Outlet } from 'react-router-dom'
import './index.css'

import Chat from './pages/Chat.jsx'
import Memories from './pages/Memories.jsx'
import Files from './pages/Files.jsx'

function Layout() {
  return (
    <div className="min-h-screen max-w-4xl mx-auto p-6 space-y-8">
      <header className="flex justify-between items-center">
        <h1 className="text-xl font-bold">Personalized Chatbot</h1>
        <nav className="flex gap-6 text-lg">
          <Link to="/">Chat</Link>
          <Link to="/memories">Memories</Link>
          <Link to="/files">Files</Link>
        </nav>
      </header>
      <Outlet />
    </div>
  )
}

const router = createBrowserRouter([
  {
    path: '/',
    element: <Layout />,
    children: [
      { index: true, element: <Chat /> },
      { path: 'memories', element: <Memories /> },
      { path: 'files', element: <Files /> },
    ]
  }
])

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>,
)

