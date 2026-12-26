// Decode the first instruction of every fixed-size slot of the current program's first block
// with the language's default context (optionally overriding context fields).
// Prints "<offset-hex> <len> <text>" per slot, "<offset> 0 BAD" when the language rejects it.
// Script args: <slot> <outfile> [ctxfield=value ...]
//@category Testing

import java.io.PrintStream;
import java.math.BigInteger;
import java.util.Map;
import java.util.HashSet;
import java.util.Set;
import ghidra.app.plugin.processors.sleigh.ConstructState;
import ghidra.app.plugin.processors.sleigh.symbol.Symbol;
import java.util.TreeMap;
import ghidra.app.plugin.processors.sleigh.Constructor;
import ghidra.app.plugin.processors.sleigh.SleighLanguage;
import ghidra.app.plugin.processors.sleigh.SleighInstructionPrototype;
import ghidra.app.plugin.processors.sleigh.symbol.SubtableSymbol;

import ghidra.app.script.GhidraScript;
import ghidra.app.util.PseudoInstruction;
import ghidra.program.model.address.Address;
import ghidra.program.model.lang.InstructionPrototype;
import ghidra.program.model.lang.Language;
import ghidra.program.model.lang.ProcessorContextImpl;
import ghidra.program.model.lang.Register;
import ghidra.program.model.mem.DumbMemBufferImpl;
import ghidra.program.model.mem.MemBuffer;
import ghidra.program.model.mem.MemoryBlock;

public class DumpSlots extends GhidraScript {
	private static void collect(ConstructState state, Set<Constructor> selected) {
		if (state == null) return;
		if (state.getConstructor() != null) selected.add(state.getConstructor());
		for (int i = 0; i < state.getNumSubStates(); i++) collect(state.getSubState(i), selected);
	}
	@Override
	protected void run() throws Exception {
		String[] args = getScriptArgs();
		int slot = Integer.decode(args[0]);
		PrintStream out = new PrintStream(args[1]);
		Language lang = currentProgram.getLanguage();
		SubtableSymbol root = (SubtableSymbol) ((SleighLanguage) lang).getSymbolTable().findGlobalSymbol("instruction");
		Map<Integer, Long> hits = new TreeMap<>();
		Map<Integer, Long> first = new TreeMap<>();
		Map<String, Long> allHits = new TreeMap<>();
		Map<String, Long> allFirst = new TreeMap<>();
		ProcessorContextImpl ctx = new ProcessorContextImpl(lang);
		Register cr = lang.getContextBaseRegister();
		if (cr != null && cr != Register.NO_CONTEXT) {
			ctx.setRegisterValue(currentProgram.getProgramContext().getDefaultDisassemblyContext());
		}
		for (int i = 2; i < args.length; i++) {
			String[] kv = args[i].split("=");
			ctx.setValue(lang.getRegister(kv[0]), new BigInteger(kv[1]));
		}
		MemoryBlock block = currentProgram.getMemory().getBlocks()[0];
		Address base = block.getStart();
		long size = block.getSize();
		for (long off = 0; off + slot <= size; off += slot) {
			Address a = base.add(off);
			String text;
			int n;
			InstructionPrototype proto = null;
			try {
				MemBuffer buf = new DumbMemBufferImpl(currentProgram.getMemory(), a);
				proto = lang.parse(buf, ctx, false);
				PseudoInstruction pi = new PseudoInstruction(currentProgram, a, proto, buf, ctx);
				text = pi.toString();
				n = pi.getLength();
			}
			catch (Exception e) {
				text = "BAD";
				n = 0;
			}
			if (n > 0) {
				Constructor c = ((SleighInstructionPrototype) proto).getRootState().getConstructor();
				if (c.getParent() != root) {
					throw new IllegalStateException("Unexpected root constructor table");
				}
				hits.merge(c.getId(), 1L, Long::sum);
				first.putIfAbsent(c.getId(), off);
				Set<Constructor> selected = new HashSet<>();
				collect(((SleighInstructionPrototype) proto).getRootState(), selected);
				for (Constructor chosen : selected) {
					String key = chosen.getParent().getName() + ":" + chosen.getId();
					allHits.merge(key, 1L, Long::sum);
					allFirst.putIfAbsent(key, off);
				}
			}
			out.printf("%08x %d %s%n", off, n, text);
		}
		out.close();
		try (PrintStream coverage = new PrintStream(args[1] + ".all-constructors.tsv")) {
			coverage.println("table\tid\tsource\tline\thits\tfirst_offset");
			for (Symbol symbol : ((SleighLanguage) lang).getSymbolTable().getSymbolList()) {
				if (!(symbol instanceof SubtableSymbol)) continue;
				SubtableSymbol table = (SubtableSymbol) symbol;
				for (int i = 0; i < table.getNumConstructors(); i++) {
					Constructor c = table.getConstructor(i);
					String key = table.getName() + ":" + c.getId();
					coverage.printf("%s\t%d\t%s\t%d\t%d\t%s%n", table.getName(), c.getId(),
						c.getSourceFile(), c.getLineno(), allHits.getOrDefault(key, 0L),
						allFirst.containsKey(key) ? Long.toHexString(allFirst.get(key)) : "-");
				}
			}
			if (coverage.checkError()) throw new java.io.IOException("Failed to write all constructor coverage");
		}
		try (PrintStream coverage = new PrintStream(args[1] + ".constructors.tsv")) {
			coverage.println("id\tsource\tline\thits\tfirst_offset");
			for (int i = 0; i < root.getNumConstructors(); i++) {
				Constructor c = root.getConstructor(i);
				int id = c.getId();
				coverage.printf("%d\t%s\t%d\t%d\t%s%n", id, c.getSourceFile(), c.getLineno(),
					hits.getOrDefault(id, 0L), first.containsKey(id) ? Long.toHexString(first.get(id)) : "-");
			}
			if (coverage.checkError()) {
				throw new java.io.IOException("Failed to write constructor coverage");
			}
		}
	}
}
