import React, { useEffect, useRef } from 'react';
import * as d3 from 'd3';
import './NetworkTopology.css';

const NetworkTopology = ({ tasks, challenges }) => {
  const svgRef = useRef();

  useEffect(() => {
    if (!svgRef.current) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const width = svgRef.current.clientWidth;
    const height = 350;

    // Create nodes
    const nodes = [
      { id: 'honest', type: 'honest', x: width * 0.2, y: height * 0.5, label: '诚实节点' },
      { id: 'malicious', type: 'malicious', x: width * 0.8, y: height * 0.5, label: '恶意节点' },
      { id: 'juror1', type: 'juror', x: width * 0.4, y: height * 0.2, label: '陪审团1' },
      { id: 'juror2', type: 'juror', x: width * 0.5, y: height * 0.8, label: '陪审团2' },
      { id: 'juror3', type: 'juror', x: width * 0.6, y: height * 0.2, label: '陪审团3' },
    ];

    // Create links
    const links = [
      { source: 'honest', target: 'juror1' },
      { source: 'honest', target: 'juror2' },
      { source: 'honest', target: 'juror3' },
      { source: 'malicious', target: 'juror1' },
      { source: 'malicious', target: 'juror2' },
      { source: 'malicious', target: 'juror3' },
    ];

    // Draw links with animation
    const linkElements = svg.selectAll('line')
      .data(links)
      .enter()
      .append('line')
      .attr('x1', d => nodes.find(n => n.id === d.source).x)
      .attr('y1', d => nodes.find(n => n.id === d.source).y)
      .attr('x2', d => nodes.find(n => n.id === d.target).x)
      .attr('y2', d => nodes.find(n => n.id === d.target).y)
      .attr('stroke', '#667eea')
      .attr('stroke-width', 2)
      .attr('opacity', 0.3)
      .attr('stroke-dasharray', '5,5')
      .transition()
      .duration(1000)
      .attr('opacity', 0.6);

    // Draw nodes
    const nodeGroups = svg.selectAll('g.node-group')
      .data(nodes)
      .enter()
      .append('g')
      .attr('class', 'node-group')
      .attr('transform', d => `translate(${d.x}, ${d.y})`);

    nodeGroups.append('circle')
      .attr('r', 35)
      .attr('class', d => `node ${d.type}`)
      .attr('fill', d => {
        if (d.type === 'honest') return '#10b981';
        if (d.type === 'malicious') return '#ef4444';
        return '#667eea';
      })
      .attr('stroke', '#ffffff')
      .attr('stroke-width', 2)
      .style('filter', 'drop-shadow(0 0 10px rgba(102, 126, 234, 0.5))');

    nodeGroups.append('text')
      .attr('text-anchor', 'middle')
      .attr('dy', 60)
      .attr('fill', '#ffffff')
      .attr('font-size', '14px')
      .attr('font-weight', 'bold')
      .text(d => d.label);

    // Animate malicious node if challenged
    if (challenges.length > 0) {
      const maliciousNode = nodeGroups.filter(d => d.id === 'malicious');
      maliciousNode.select('circle')
        .transition()
        .duration(500)
        .attr('r', 45)
        .attr('fill', '#ef4444')
        .transition()
        .duration(500)
        .attr('r', 35)
        .on('end', function repeat() {
          d3.select(this)
            .transition()
            .duration(1000)
            .attr('opacity', 0.3)
            .transition()
            .duration(1000)
            .attr('opacity', 1)
            .on('end', repeat);
        });
    }

    // Add pulsing effect to honest node
    const honestNode = nodeGroups.filter(d => d.id === 'honest');
    honestNode.select('circle')
      .transition()
      .duration(2000)
      .ease(d3.easeSinInOut)
      .attr('r', 40)
      .transition()
      .duration(2000)
      .ease(d3.easeSinInOut)
      .attr('r', 35)
      .on('end', function repeat() {
        d3.select(this)
          .transition()
          .duration(2000)
          .ease(d3.easeSinInOut)
          .attr('r', 40)
          .transition()
          .duration(2000)
          .ease(d3.easeSinInOut)
          .attr('r', 35)
          .on('end', repeat);
      });

  }, [tasks, challenges]);

  return (
    <div className="network-topology">
      <svg ref={svgRef} width="100%" height="350"></svg>
    </div>
  );
};

export default NetworkTopology;

