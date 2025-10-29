import { Brain, ShoppingCart } from 'lucide-react'

const Header = () => {
  return (
    <header className="bg-gradient-to-r from-primary-600 to-primary-700 text-white shadow-lg">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-2">
            <ShoppingCart className="h-8 w-8" />
            <Brain className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold">Instacart MBA AI Chatbot</h1>
            <p className="text-sm text-primary-200">Ask questions about products, patterns, and insights</p>
          </div>
        </div>
      </div>
    </header>
  )
}

export default Header

