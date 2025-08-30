#!/usr/bin/env python3
"""
Simple script to view MongoDB data
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
import json

async def view_data():
    # Connect to MongoDB
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client.defect_ai_db
    
    print("🗄️  MongoDB Data Viewer")
    print("=" * 50)
    
    # List all collections
    collections = await db.list_collection_names()
    print(f"📁 Collections: {collections}")
    print()
    
    # View customers
    print("👥 CUSTOMERS:")
    print("-" * 30)
    async for customer in db.customers.find():
        print(f"📧 Email: {customer['email']}")
        print(f"🏢 Company: {customer['companyName']}")
        print(f"📊 Images Analyzed: {customer['totalImagesAnalyzed']}")
        print(f"📅 Created: {customer['createdAt']}")
        print(f"🔐 Last Login: {customer.get('lastLogin', 'Never')}")
        print("-" * 30)
    
    # View defect analyses
    print("\n🔍 DEFECT ANALYSES:")
    print("-" * 30)
    count = await db.defect_analyses.count_documents({})
    if count == 0:
        print("No defect analyses found yet.")
    else:
        async for analysis in db.defect_analyses.find().limit(10):
            print(f"🆔 ID: {analysis['_id']}")
            print(f"👤 Customer: {analysis.get('customerId', 'Unknown')}")
            print(f"🏷️  Category: {analysis.get('category', 'Unknown')}")
            print(f"⚠️  Defect Found: {analysis.get('defectFound', 'Unknown')}")
            print(f"📅 Date: {analysis.get('createdAt', 'Unknown')}")
            print("-" * 30)
    
    # Summary stats
    customer_count = await db.customers.count_documents({})
    analysis_count = await db.defect_analyses.count_documents({})
    
    print(f"\n📊 SUMMARY:")
    print(f"Total Customers: {customer_count}")
    print(f"Total Analyses: {analysis_count}")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(view_data())
