import { NextResponse } from "next/server"

export async function GET(request: Request) {
  const { searchParams } = new URL(request.url)
  const lat = searchParams.get("lat")
  const lng = searchParams.get("lng")
  const zipCode = searchParams.get("zipCode")

  // Default to Washington, DC coordinates
  const latitude = lat ? Number.parseFloat(lat) : 38.9072
  const longitude = lng ? Number.parseFloat(lng) : -77.0369
  
  console.log("[strawhats] Fetching air quality data from Python Backend for:", { latitude, longitude })

  try {
    // Call the FastAPI backend
    const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000"
    const response = await fetch(`${backendUrl}/air-quality?lat=${latitude}&lng=${longitude}`)
    
    if (!response.ok) {
      throw new Error(`Backend responded with status: ${response.status}`)
    }

    const data = await response.json()
    return NextResponse.json(data)
    
  } catch (error) {
    console.error("[strawhats] Backend API error:", error)
    return NextResponse.json({ error: "Failed to fetch data from backend" }, { status: 500 })
  }
}