package family.gate;

import java.util.Locale;

final class Practice {
    static final long GOAL = 1800000;
    static String clean(String s) {
        return s.toLowerCase(Locale.US).replace("’","'").replace("i'm","i am")
            .replace("it's","it is").replace("what's","what is").replace("i'd","i would")
            .replaceAll("[^a-z]+"," ").trim();
    }
    static long credit(String target,String heard,long start,long end,boolean today) {
        if (!today || start<0 || end-start<400 || heard==null ||
            !clean(target).equals(clean(heard))) return 0;
        return Math.min(end-start, Math.min(10000,clean(target).split(" ").length*1200L));
    }
    static boolean release(long ms,String mode) {
        return mode.equals("open") || (mode.equals("auto") && ms>=GOAL);
    }
}
