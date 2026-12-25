// Diagnostic evidence for one imported, padded delay-slot fixture.
// Args: output.tsv entry-address [additional-entry-address ...]
// Run without auto-analysis; entry order is significant.
//@category Testing

import java.io.PrintStream;
import java.util.Arrays;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.block.BasicBlockModel;
import ghidra.program.model.block.CodeBlock;
import ghidra.program.model.block.CodeBlockIterator;
import ghidra.program.model.block.CodeBlockReference;
import ghidra.program.model.block.CodeBlockReferenceIterator;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.pcode.PcodeOp;

public class DelaySlotCheck extends GhidraScript {
    private String clean(Object value) {
        return String.valueOf(value).replace("\t", " ").replace("\r", " ").replace("\n", " ");
    }

    @Override
    protected void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 2) {
            throw new IllegalArgumentException("Expected output and at least one entry address");
        }
        try (PrintStream out = new PrintStream(args[0])) {
            out.printf("LANGUAGE\t%s\t%s%n", currentProgram.getLanguageID(),
                currentProgram.getCompilerSpec().getCompilerSpecID());
            for (int i = 1; i < args.length; i++) {
                monitor.checkCancelled();
                Address entry = toAddr(Long.decode(args[i]));
                if (!currentProgram.getMemory().contains(entry)) {
                    throw new IllegalArgumentException("Unmapped entry: " + entry);
                }
                boolean result = disassemble(entry);
                out.printf("ENTRY\t%s\t%s\t%s%n", entry, result,
                    currentProgram.getListing().getInstructionAt(entry) != null);
            }
            for (Instruction ins : currentProgram.getListing().getInstructions(true)) {
                monitor.checkCancelled();
                StringBuilder hex = new StringBuilder();
                for (byte x : ins.getBytes()) hex.append(String.format("%02x", x & 255));
                out.printf("INS\t%s\t%d\t%s\t%d\t%s\t%s\t%s\t%s%n",
                    ins.getAddress(), ins.getLength(), hex, ins.getDelaySlotDepth(),
                    ins.isInDelaySlot(), clean(ins.getFallThrough()),
                    clean(ins.getFlowType()), clean(ins));
                out.printf("FLOWS\t%s\t%s%n", ins.getAddress(), clean(Arrays.toString(ins.getFlows())));
                PcodeOp[] ops = ins.getPcode();
                out.printf("PCODE_COUNT\t%s\t%d%n", ins.getAddress(), ops.length);
                for (int i = 0; i < ops.length; i++) {
                    out.printf("PCODE\t%s\t%d\t%s%n", ins.getAddress(), i, clean(ops[i]));
                }
            }
            BasicBlockModel model = new BasicBlockModel(currentProgram);
            CodeBlockIterator blocks = model.getCodeBlocks(monitor);
            while (blocks.hasNext()) {
                monitor.checkCancelled();
                CodeBlock block = blocks.next();
                out.printf("BLOCK\t%s\t%s\t%s%n", block.getFirstStartAddress(),
                    block.getMinAddress(), block.getMaxAddress());
                CodeBlockReferenceIterator edges = block.getDestinations(monitor);
                while (edges.hasNext()) {
                    CodeBlockReference edge = edges.next();
                    out.printf("EDGE\t%s\t%s\t%s\t%s%n",
                        block.getFirstStartAddress(), edge.getReferent(),
                        edge.getReference(), clean(edge.getFlowType()));
                }
            }
            out.println("END");
            if (out.checkError()) throw new java.io.IOException("Evidence write failed");
        }
    }
}
