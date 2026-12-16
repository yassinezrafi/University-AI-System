public class TestTrajet {
    public static void main(String[] args) {
        TrajetGuide t = new TrajetGuide("El Jem", 42, "Sami");
        System.out.println(t);
        System.out.println(t.getDestination());
        System.out.println(t.getDistance());
    }
}
