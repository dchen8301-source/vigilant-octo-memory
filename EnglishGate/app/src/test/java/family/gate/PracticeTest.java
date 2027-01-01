package family.gate;
import org.junit.Test;
import static org.junit.Assert.*;
public class PracticeTest {
 @Test public void rules(){
    String t="I am ready.";
    assertEquals(1350,Practice.credit(t,"I'm ready!",100,1450,true));
    assertEquals(0,Practice.credit(t,"ready I am",100,1450,true));
    assertEquals(0,Practice.credit(t,t,-1,1450,true));
    assertEquals(0,Practice.credit(t,t,100,-1,true));
    assertEquals(0,Practice.credit(t,t,100,1450,false));
    assertEquals(3600,Practice.credit(t,t,100,20000,true));
    assertFalse(Practice.release(1799999,"auto"));
    assertTrue(Practice.release(1800000,"auto"));
    assertFalse(Practice.release(1800000,"hold"));
    assertTrue(Practice.release(0,"open"));
 }
}
