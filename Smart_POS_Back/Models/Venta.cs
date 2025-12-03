using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace Smart_POS_Back.Models;

[Table("ventas")]
public class Venta
{
    [Key]
    [Column("id")]
    public int Id { get; set; }

    [Column("usuario_id")]
    public int UsuarioId { get; set; }
    
    // Propiedad de navegación (Para acceder a los datos del Usuario fácilmente)
    [ForeignKey("UsuarioId")]
    public Usuario? Usuario { get; set; }

    [Column("fecha")]
    public DateTime Fecha { get; set; } = DateTime.Now;

    [Column("total")]
    public decimal Total { get; set; }
    
    // Lista de detalles (Los productos comprados en esta venta)
    public List<DetalleVenta>? Detalles { get; set; }
}