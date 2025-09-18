const express=require("express")
const cors=require("cors")
const axios=require("axios")
const multer=require("multer")
const path=require("path")

const server=express()
server.use(express.json())
server.use(cors())
const upload=multer({dest:"uploads/"})

server.post("/upload",upload.single("resume"),async(req,res)=>{
    const filePath=path.resolve(req.file.path)
    const post=req.body.post

    const Analyze=await axios.post("http://127.0.0.1:8000/analyze",{
            "path":filePath,
            "post":post
    })

    return res.send(Analyze.data)
})

server.listen(5000,()=>{console.log("Server Is Up")})