const esprima= require("esprima");
let input= "";
process.stdin.on("data", chunk=> input += chunk);
process.stdin.on("end", ()=> {
    // const { code,level }= JSON.parse(input);
    const code= input;
    const level= "beginner";
    const lines= code.split("\n")
    let steps= [];
    let variables= {};
    let output= "";
    function explain(line)
    {
        line= line.trim();
        if(line.startsWith("console.log"))
            return "Prints output to the console."
        if(line.startsWith("let"))
            return "Declares a block-scoped variable."
        if(line.startsWith("var"))
            return "Declares a function-scoped variable."
        if(line.startsWith("const"))
            return "Declares a constant variable."
        if(line.startsWith("if"))
            return "Checks a condition and executes code if it is true."
        if(line.startsWith("for"))
            return "Starts a loop that repeats a block of code a fixed number of times."
        if(line.startsWith("while"))
            return "Starts a loop that repeats a block of code while the condition is true."
        if(line.includes("="))
            return "Assigns a value to a variable."
        if(line.startsWith("function"))
            return "Reusable blocks of code that performs a specific tasks.";
        return "Executes a statement."
    }
    function cleanVar(env)
    {
        let clean= {};
        for(let k in env)
        {
            if(k!== "console" && !k.startsWith("_") && typeof env[k] !== "function")
            {
                clean[k] = env[k];
            }
        }
        return clean
    }
    const sandbox= {
        console: {
            log: (...args) => {
                output+= args.join("")+"\n";
            }
        }
    };
    for(let i=0; i< lines.length; i++)
    {
        let line= lines[i].trim();
        if(!line)
            continue;
        let explanation= "";
        if(level=="beginner")
        {
            explanation= explain(line);
        }
        else{
            try{
                let ast= esprima.parseScript(line);
                explanation= `AST Node: ${ast.body[0].type}`
            }
            catch{
                explanation= "Advanced AST explanation not available"
            }
        }
        try
        {
            let execLine= line;
            execLine= execLine.replace(/^let\s+(\w+)/,"sandbox.$1");
            execLine= execLine.replace(/^var\s+(\w+)/,"sandbox.$1");
            execLine= execLine.replace(/^const\s+(\w+)/,"sandbox.$1");
            const fn= new Function("sandbox",`
                with(sandbox){
                ${execLine}
                }`);
                fn(sandbox);
        }
        catch(e)
        {
            steps.push({
                line_no: i+1,
                code: line,
                explanation: e.message,
                variables: cleanVar(variables)
            });
            break
        }
        try
        {
            const vfn= new Function("sandbox", `
                with(sandbox){
                return {...this};
                }`);
                Object.assign(variables, sandbox);
        }
        catch{}
        steps.push({
            line_no: i+1,
            code: line,
            explanation,
            variables: cleanVar(variables)
        });
    }
    process.stdout.write(JSON.stringify({
        steps,
        output,
        finalVar: cleanVar(variables)
    }));
});