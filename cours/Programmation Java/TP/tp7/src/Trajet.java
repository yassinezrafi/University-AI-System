public class Trajet {
    private String destination;
    private double distance;

    public Trajet(String destination, double distance) {
        this.destination = destination;
        this.distance = distance;
    }

    public String getDestination() {
        return destination;
    }

    public double getDistance() {
        return distance;
    }

    public String toString() {
        return destination + " - " + distance + " km";
    }
}
