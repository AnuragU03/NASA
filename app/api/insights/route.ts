import { NextResponse } from "next/server"

export async function POST(request: Request) {
    try {
        const body = await request.json()

        console.log("[strawhats] Requesting AI insights from Python Backend")

        // Call the FastAPI backend
        const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000"

        const response = await fetch(`${backendUrl}/insights`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(body),
        })

        if (!response.ok) {
            const errorText = await response.text()
            console.error(`Backend error: ${response.status} - ${errorText}`)
            throw new Error(`Backend responded with status: ${response.status}`)
        }

        const data = await response.json()
        return NextResponse.json(data)

    } catch (error) {
        console.error("[strawhats] Backend API error:", error)
        return NextResponse.json({ error: "Failed to generate insights" }, { status: 500 })
    }
}
