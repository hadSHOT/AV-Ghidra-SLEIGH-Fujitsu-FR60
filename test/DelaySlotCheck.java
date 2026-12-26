// Diagnostic evidence for one imported, padded delay-slot fixture.
// Single: output.tsv entry-address [additional-entry-address ...]
// Batch: batch jobs.tsv evidence-directory language (one imported program per job)
// Run without auto-analysis; entry order is significant.
//@category Testing

import java.io.PrintStream;
import java.util.Arrays;
import java.nio.file.Files;
import java.nio.file.Path;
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
        if (args.length == 4 && args[0].equals("batch")) {
            runBatch(Path.of(args[1]), Path.of(args[2]), args[3]);
            return;
        }
        if (args.length < 2) {
            throw new IllegalArgumentException("Expected output and at least one entry address");
        }
        writeEvidence(Path.of(args[0]), Arrays.copyOfRange(args, 1, args.length));
    }

    private void runBatch(Path jobs, Path evidence, String language) throws Exception {
        String name = currentProgram.getName();
        if (!name.matches("DS-[A-Za-z0-9-]+\\.bin") ||
                !currentProgram.getLanguageID().toString().equals(language + ":BE:16:default")) {
            throw new IllegalArgumentException("Unexpected batch program or language: " + name);
        }
        String[] entries = null;
        for (String line : Files.readAllLines(jobs)) {
            String[] fields = line.split("\\t", -1);
            if (fields.length != 2 || fields[1].isBlank()) {
                throw new IllegalArgumentException("Malformed batch job: " + line);
            }
            if (fields[0].equals(name)) {
                if (entries != null) {
                    throw new IllegalArgumentException("Duplicate batch job: " + name);
                }
                entries = fields[1].split(" ");
            }
        }
        if (entries == null) {
            throw new IllegalArgumentException("Missing batch job: " + name);
        }
        Path target = evidence.resolve(name.substring(0, name.length() - 4) + "." + language + ".tsv");
        if (Files.exists(target)) {
            throw new IllegalStateException("Duplicate evidence: " + target);
        }
        // Publish only completed TSVs; a failed script must not leave a valid-looking result.
        Path temporary = Files.createTempFile(evidence, ".delay-slot-", ".tmp");
        try {
            writeEvidence(temporary, entries);
            Files.move(temporary, target);
        }
        finally {
            Files.deleteIfExists(temporary);
        }
    }

    private void writeEvidence(Path output, String[] entries) throws Exception {
        try (PrintStream out = new PrintStream(output.toFile())) {
            out.printf("LANGUAGE\t%s\t%s%n", currentProgram.getLanguageID(),
                currentProgram.getCompilerSpec().getCompilerSpecID());
            for (String address : entries) {
                monitor.checkCancelled();
                Address entry = toAddr(Long.decode(address));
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
